# Automate the Boring Stuff with Joseph, 1st Edition: Windows Lockscreens

## To Run
```powershell
git clone https://github.com/joeriddles/windows-lockscreen-copier.git
cd ./windows-lockscreen-copier/
./download-lockscreens.ps1
```

## Tests

Run the PowerShell copier tests on Windows with Python 3.11. The tests generate
images in a temporary user profile and run the script against those files.

```powershell
py -3.11 -m pip install -r requirements.txt
py -3.11 -m unittest discover -s tests -v
```
