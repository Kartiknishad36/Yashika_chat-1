"""Filters / notes / play-mode style DB helpers (Shizu parity, null-safe)."""
from typing import Dict, List, Union

from yashika import db as mongodb

if mongodb is not None:
    filtersdb = mongodb.filters
    notesdb = mongodb.notes
    langdb = mongodb.language
    onoffdb = mongodb.onoffper
    autoenddb = mongodb.autoend
else:
    filtersdb = notesdb = langdb = onoffdb = autoenddb = None

loop = {}
playtype = {}
playmode = {}
channelconnect = {}
langm = {}
pause = {}
mute = {}
active = []
activevideo = []
nonadmin = {}
vlimit = []
maintenance = []
autoend = {}
greeting_message = {"welcome": {}, "goodbye": {}}


async def get_filters_count() -> dict:
    if filtersdb is None:
        return {"chats_count": 0, "filters_count": 0}
    chats_count = filters_count = 0
    async for chat in filtersdb.find({"chat_id": {"$lt": 0}}):
        names = await get_filters_names(chat["chat_id"])
        filters_count += len(names)
        chats_count += 1
    return {"chats_count": chats_count, "filters_count": filters_count}


async def _get_filters(chat_id: int) -> Dict[str, int]:
    if filtersdb is None:
        return {}
    _filters = await filtersdb.find_one({"chat_id": chat_id})
    if not _filters:
        return {}
    return _filters.get("filters", {})


async def get_filters_names(chat_id: int) -> List[str]:
    return list(await _get_filters(chat_id))


async def get_filter(chat_id: int, name: str) -> Union[bool, dict]:
    name = name.lower().strip()
    _filters = await _get_filters(chat_id)
    return _filters.get(name, False)


async def save_filter(chat_id: int, name: str, _filter: dict):
    if filtersdb is None:
        return
    name = name.lower().strip()
    _filters = await _get_filters(chat_id)
    _filters[name] = _filter
    await filtersdb.update_one({"chat_id": chat_id}, {"$set": {"filters": _filters}}, upsert=True)


async def delete_filter(chat_id: int, name: str) -> bool:
    if filtersdb is None:
        return False
    filtersd = await _get_filters(chat_id)
    name = name.lower().strip()
    if name in filtersd:
        del filtersd[name]
        await filtersdb.update_one({"chat_id": chat_id}, {"$set": {"filters": filtersd}}, upsert=True)
        return True
    return False


async def deleteall_filters(chat_id: int):
    if filtersdb is None:
        return
    return await filtersdb.delete_one({"chat_id": chat_id})


async def get_note(chat_id: int, name: str):
    if notesdb is None:
        return False
    name = name.lower().strip()
    _notes = await notesdb.find_one({"chat_id": chat_id})
    if not _notes:
        return False
    return _notes.get("notes", {}).get(name, False)


async def save_note(chat_id: int, name: str, note: dict):
    if notesdb is None:
        return
    name = name.lower().strip()
    _notes = await notesdb.find_one({"chat_id": chat_id})
    notes = (_notes or {}).get("notes", {})
    notes[name] = note
    await notesdb.update_one({"chat_id": chat_id}, {"$set": {"notes": notes}}, upsert=True)


async def get_lang(chat_id: int):
    if chat_id in langm:
        return langm[chat_id]
    if langdb is None:
        return "en"
    mode = await langdb.find_one({"chat_id": chat_id})
    if not mode:
        langm[chat_id] = "en"
        return "en"
    langm[chat_id] = mode.get("lang", "en")
    return langm[chat_id]


async def set_lang(chat_id: int, lang: str):
    langm[chat_id] = lang
    if langdb is None:
        return
    await langdb.update_one({"chat_id": chat_id}, {"$set": {"lang": lang}}, upsert=True)
