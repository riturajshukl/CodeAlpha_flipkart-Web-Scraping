import subprocess, sys, os
os.chdir(r'c:\Users\Rituraj Shukla\Downloads\scraping')
proc = subprocess.run([
    r'C:\Users\Rituraj Shukla\AppData\Local\Microsoft\WindowsApps\python3.11.exe',
    'flipkart.py'
], input='1\n', text=True, capture_output=True)
print(proc.stdout)
print(proc.stderr)
print('returncode', proc.returncode)
