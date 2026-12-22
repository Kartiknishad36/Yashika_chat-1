import glob
from os.path import basename, dirname, isfile


def __list_all_modules():
    mod_paths = glob.glob(dirname(__file__) + "/*.py")
    all_modules = []
    for f in mod_paths:
        if not isfile(f) or f.endswith("__init__.py"):
            continue
        name = basename(f)[:-3]
        if name.isidentifier():
            all_modules.append(name)
    return sorted(all_modules)


ALL_MODULES = __list_all_modules()
__all__ = ALL_MODULES + ["ALL_MODULES"]
