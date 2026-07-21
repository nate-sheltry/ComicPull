# ComicPull Python Script
Download the repository.

Includes install scripts for windows and linux to install needed dependencies to the system.

Relies on *moistfella*'s [Comic-Book-Downloader](https://github.com/moistfella/comic-book-downloader) python cmd-line application and utilizes League of Comic Geeks for pull lists.

## Setup
On first run, two .yaml files will be generated and the program will exit early. 
The Config file will need the location of comic-book-downloader, your username and your password.

Using playwright the script will log in to League of Comic Geeks get your pull list for the week, screenshot it and then verify if the comics are out or not.

If the comics are out it will try to download them using *moistfella*'s application. It then verifies if the file is present if so it will mark the issue as downloaded, otherwise it will mark it as not found.

The Catalogue .yaml file keeps track of what's been downloaded, and downloads are stored in a downloads folder.

At the end the application will send a notification to your OS giving you an update of what happened and a screenshot of this week's pull list as the icon.

## Automating Your Pulls
You can set up a task on windows using task scheduler to automate the run.bat or even the python script itself to run however frequently you want.