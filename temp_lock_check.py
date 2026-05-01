import psutil
path = r'C:\KLTN\KLTN_project\test\reports\run_20260501_185327'
locked = []
for p in psutil.process_iter(['pid', 'name']):
    try:
        for f in p.open_files():
            if f.path and f.path.startswith(path):
                locked.append((p.pid, p.name(), f.path))
    except (psutil.AccessDenied, psutil.NoSuchProcess):
        continue
if locked:
    for pid, name, fp in locked:
        print(pid, name, fp)
else:
    print('no open file handles found')
