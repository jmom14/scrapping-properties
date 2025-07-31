from inmuebles_24.extract import extract
import csv

# url = "https://www.inmuebles24.com/departamentos-en-renta-en-narvarte-oriente-ciudad-de-benito-juarez-o-narvarte-poniente-ciudad-de-benito-juarez-o-vertiz-narvarte-o-piedad-narvarte-con-2-recamaras-ordenado-por-precio-ascendente.html"
url = "https://www.inmuebles24.com/departamentos-en-renta-de-26000-a-70000-pesos-q-narvarte.html"


async def scrapper():

    await extract(url)

    # with open("output.csv", "w", newline="", encoding="utf-8") as csvfile:
    #     csvwriter = csv.writer(csvfile)
    #     if items:
    #         headers = items[0].keys()
    #         if headers:
    #             csvwriter.writerow(headers)

    #         for item in items:
    #             csvwriter.writerow(item.values())
