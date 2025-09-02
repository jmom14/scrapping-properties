from inmuebles_24.scrapper import scrapper
import sys

# import asyncio
# asyncio.run(scrapper())

URL = ""
if len(sys.argv) > 1:
    URL = sys.argv[1]
else:
    URL = "https://www.inmuebles24.com/departamentos-en-renta-en-benito-juarez.html"

scrapper(URL)
