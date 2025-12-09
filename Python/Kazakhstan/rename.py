import os

path = "C:/Users/MSI/Downloads/Router"

files = os.listdir(path)

for file in files:
    src = os.path.join(path, file)
    # Full path to new file name
    dst = os.path.join(path, file.replace('0609', '0618'))

    os.rename(src, dst)