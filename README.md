# Project 2: Server Health Checker

This is a simple Python command-line tool that automatically checks if a list of websites and servers are running correctly.

## What it Does
- Reads a list of website URLs from a `config.json` file.
- Checks all websites at the exact same time using multi-threading.
- Automatically retries failed connections up to 3 times.
- Flags any website that takes longer than 500ms to answer as `[slow]`.
- Prints a clean summary and lists all broken websites at the bottom.

## How to Review My Code
Please click on the **"Files changed"** tab at the top of the Pull Request page to view my code!