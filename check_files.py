import os

folder = os.path.dirname(os.path.abspath(__file__))
print("Project folder:", folder)
print()
print("Folder-kulla irukkaradhu:")
for name in os.listdir(folder):
    print("  ", repr(name))

templates = os.path.join(folder, "templates")
print()
if os.path.exists(templates):
    print("templates kulla irukkaradhu:")
    for name in os.listdir(templates):
        print("  ", repr(name))
else:
    print("templates folder illa!")