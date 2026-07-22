from playwright.sync_api import sync_playwright, Playwright
import subprocess
import time
import os
from desktop_notifier import DesktopNotifierSync
from datetime import datetime
import yaml
from pathlib import Path
import re

CONFIG_DIR = "./config.yaml"
NOTIFIER = DesktopNotifierSync("Comic Pull", Path(__file__).parent / "screenshot.png")

class Issue:
    def __init__(self, name, date, cover_img):
        self.name = name
        self.date = date
        self.image = cover_img
        try:
            self.year = datetime.fromtimestamp(float(date)).year
        except:
            self.year = datetime.now().year
    
    def __str__(self):
        return f"Name: {self.name}\t\tDate: {datetime.date(self.time)}"
        
class Catalogue:
    def __init__(self, file_dir='./catalogue.yaml'):
        self.downloaded_issues = {}
        self.file_dir = file_dir
        if(os.path.exists(file_dir)):
            with open(file_dir, 'r') as file:
                self.downloaded_issues = yaml.safe_load(file)
        else:
            with open(file_dir, 'w') as file:
                yaml.dump({}, file)
    
    def add_issues(self, issues):
        dct = {}
        for i in issues:
            dct[i.name] = i.date
        self.downloaded_issues |= dct
        
    def issue(self, issue):
        self.downloaded_issues[issue.name] = issue.date
    
    def save(self):
        with open(self.file_dir, 'w') as file:
            yaml.dump(self.downloaded_issues, file)
        

issues = []
catalogue = Catalogue()

def GetPullList(username, password):
    with sync_playwright() as p:
        chromium = p.chromium
        browser = chromium.launch(headless=False)
        page = browser.new_page()
        page.goto("https://leagueofcomicgeeks.com/")
        page.wait_for_load_state("domcontentloaded")
        page.click('a[href="/login"]')
        page.wait_for_load_state("domcontentloaded") 
        page.fill('input[name="username"]', username)
        page.fill('input[name="password"]', password)
        page.click('input[id="submit"]')
        page.wait_for_load_state("domcontentloaded") 
        page.click(f'a[href="/profile/{username.lower()}/pull-list"]')
        page.wait_for_load_state("domcontentloaded")
        page.wait_for_timeout(500)
        page.screenshot(path="screenshot.png")
        page.wait_for_timeout(4500)
        items = page.query_selector_all("li.issue")
        for issue in items:
            name_num = issue.query_selector(".title").get_attribute("data-sorting")
            date = issue.query_selector(".details .date").get_attribute("data-date")
            if(name_num in list(catalogue.downloaded_issues)):
                if(catalogue.downloaded_issues[name_num] == date): continue
            img = issue.query_selector("a img.lazy.loaded").get_attribute("src")
            issues.append(Issue(
                name_num,
                date,
                img
            ))
            print(f"{name_num} - Found On Pull List This Week")

def VerifyIssue(issue):
    items = os.listdir("./downloads")
    name = issue.name.replace("#","")
    parts = name.split(" ")
    nameIsTrue = False
    yearIsTrue = False
    for j in items:
        if(all(x in j for x in parts)):
            nameIsTrue = True
        possibleYears = re.findall(r'(\d{4})', j)
        for x in possibleYears:
            if(int(x) in [issue.year-1, issue.year, issue.year+1]):
                yearIsTrue = True
        return yearIsTrue and nameIsTrue
    

def RetrievePullList(_dir, username):
    Path("./downloads").mkdir(exist_ok=True)
    for i in issues:
        if(time.time() < int(i.date)):
            continue
        containsItem = VerifyIssue(i)
        if containsItem:
            continue
        process = subprocess.Popen(
            ["python", f"{_dir}\\main.py"],
            shell=True,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        stdout, _ = process.communicate(f"1\n{i.name} ({i.year})\n1\n")
    downloaded = [];not_out = [];failed = []
    for i in issues:
        if(VerifyIssue(i)):
            print(f"{i.name}: Downloaded Successfully")
            downloaded.append(i)
        elif(int(i.date) > time.time()):
            print(f"{i.name}: Issue Not Out Yet")
            not_out.append(i)
        else:
            print(f"{i.name}: Failed to Find/Download")
            failed.append(i)
    catalogue.add_issues(downloaded)
    catalogue.save()
    NOTIFIER.send(
        f"Comic Book Pull List - Date: {datetime.now().date()}",
        f"Downloaded: {len(downloaded)}\n"+
        f"Not Out: {len(not_out)}\n"+
        f"Failed: {len(failed)}"
    )
    
def main():
    ComicBookDownloaderDir = None
    Username = None
    Password = None
    if(os.path.exists(CONFIG_DIR)):
        with open(CONFIG_DIR, "r") as file:
            config_data = yaml.safe_load(file)
            ComicBookDownloaderDir = config_data["ComicBookDownloaderDir"]
            Username = config_data["Username"]
            Password = config_data["Password"]
        
        if(ComicBookDownloaderDir == None or Username == None or Password == None):
            return 1
    else:
        with open(CONFIG_DIR, "w") as file:
            yaml.dump({
                    "ComicBookDownloaderDir":None,
                    "Username": None,
                    "Password": None
                }, file)
        return 1
    
    GetPullList(Username, Password)

    if(len(issues) < 1):
        print("Nothing on Pull List this week.")
        NOTIFIER.send(
            f"Comic Book Pull List - Date: {datetime.now().date()}",
            f"No issues found on pull list.",
        )
        return 0
    else:
        RetrievePullList(ComicBookDownloaderDir, Username)
        return 0

if __name__ == "__main__":
    main()