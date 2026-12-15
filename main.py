import os
import shutil
import subprocess
import winreg

def yes(msg):
    while True:
        a = input(msg + " (y/n): ").strip().lower()
        if a in ("y", "yes"):
            return True
        if a in ("n", "no"):
            return False

def kill_fl():
    print("Closing FL Studio...")
    for name in ("FL64.exe", "FL.exe"):
        subprocess.run(["taskkill", "/F", "/IM", name], capture_output=True)
    print("Done.")

def del_folder(path):
    if os.path.isdir(path):
        shutil.rmtree(path, ignore_errors=True)
        print("Removed", path)
    else:
        print("Skip", path)

def del_key(root, path):
    try:
        winreg.DeleteKeyEx(root, path)
        print("Removed", path)
        return
    except FileNotFoundError:
        print("Skip", path)
        return
    except OSError:
        pass
    try:
        with winreg.OpenKey(root, path, 0, winreg.KEY_ALL_ACCESS) as k:
            while True:
                try:
                    sub = winreg.EnumKey(k, 0)
                except OSError:
                    break
                del_key(root, path + "\\" + sub)
        winreg.DeleteKey(root, path)
        print("Removed", path)
    except Exception as e:
        print("Failed", e)

def main():
    print("FabFilter cleanup")
    print()

    if not yes("Start"):
        print("Cancelled ): ")
        return

    if yes("Close FL"):
        kill_fl()

    if yes("Clear registry"):
        del_key(winreg.HKEY_CURRENT_USER, r"Software\FabFilter")
        try:
            del_key(winreg.HKEY_LOCAL_MACHINE, r"Software\FabFilter")
        except Exception:
            pass

    if yes("Clear CLSID"):
        ids = [
            "{FC49FD6E-2A58-11E2-87E3-58076288709B}",
            "{08EB28AE-17FA-11E0-A693-8D5FDFD72085}",
            "{53C412DA-8EE8-11E1-A8A2-7C01BBE59B18}",
            "{FF52984E-3467-4780-BA9B-C6161593D2F5}",
            "{59445067-049F-4805-985F-F95058CAA137}",
            "{AE3E1F4F-398D-43FF-A659-E18CB133E803}",
        ]
        for i in ids:
            del_key(winreg.HKEY_CURRENT_USER, r"Software\Classes\CLSID\\" + i)

    if yes("Clear folders"):
        home = os.path.expanduser("~")
        del_folder(os.path.join(home, "Documents", "FabFilter"))
        del_folder(os.path.join(home, "AppData", "Roaming", "FabFilter"))
        del_folder(os.path.join(home, "AppData", "Local", "FabFilter"))

    if yes("Clear FL cache"):
        home = os.path.expanduser("~")
        roots = [
            os.path.join(home, "Documents", "Image-Line", "FL Studio", "Plugin database"),
            os.path.join(home, "AppData", "Roaming", "Image-Line", "FL Studio", "Plugin database"),
        ]
        for root in roots:
            if not os.path.isdir(root):
                continue
            for dirpath, _, files in os.walk(root):
                for f in files:
                    if f.lower().endswith((".db", ".cache", ".idx", ".nfo")):
                        fp = os.path.join(dirpath, f)
                        try:
                            os.remove(fp)
                            print("Removed", fp)
                        except Exception:
                            pass

    print()
    print("Done (:")
    print("Reboot then open FL")

if __name__ == "__main__":
    main()