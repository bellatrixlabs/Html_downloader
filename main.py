import os

import sqlite3
import time

import requests
from bs4 import BeautifulSoup
from rich import print
from rich.console import Console

# os.makedirs("downloaded")

console = Console()



# crie a pasta "downloaded" no seu diretório se não existir 
pasta = "downloaded"


db = sqlite3.connect("historico.db")


db.execute("CREATE TABLE IF NOT EXISTS historico (titulo TEXT, url TEXT)")


headers = {"User-Agent": ("APITESTER/2.0 (Android)")}


pag = ""


while True:
    console.print("[bold]Html Downloader[/bold]\n")
    print("1. Baixar página\n2. Histórico\n3. Sair\n")
    escolha = input(">>> ")

    if escolha == "1":
        print("\033c", end="")
        while True:
            console.print(f"[bold]Headers:\n[green]>>>[/green] {headers}[/bold]\n\n")

            print("Digite 'q' para voltar...\n")
            link = input("Cole um link: ")
            print("\n")

            if link == "q":
                break

            inicio_requisicao = time.perf_counter()

            try:
                resultado = requests.get(link, headers=headers, timeout=10)
                soup = BeautifulSoup(resultado.text, "html.parser")

            except requests.exceptions.MissingSchema:
                print("Você esqueceu: 'https://'...\nContinuando....\n")

                link_com_http = f"https://{link}"
                resultado = requests.get(link_com_http, headers=headers, timeout=10)
                soup = BeautifulSoup(resultado.text, "html.parser")

            except requests.exceptions.ConnectTimeout:
                print("Conexão execida. Tentando novamente...\n")
                resultado = requests.get(link, headers=headers, timeout=10)
                soup = BeautifulSoup(resultado.text, "html.parser")
                
            except requests.exceptions.InvalidURL:
                console.print("[bold][red]>>>[/red][/bold] Url inválida.\n")
                time.sleep(1)               
                print("\033c", end="")
                break
                
            fim_requisicao = time.perf_counter()
            total = fim_requisicao - inicio_requisicao

            with open("log.txt", "a") as log:
                log.write(
                    f"Url: {link}\nStatus: {resultado.status_code}\nVelocidade de requisição: {round(total)}s.\n"
                )
                log.close()

            if resultado.status_code == 200:
                titulo_pagina = soup.find("title").text
                print(
                    f"[bold]>>> Titulo da página:[/bold] {titulo_pagina}\n[bold]>>> Url:[bold] {link}"
                )
                console.print("[bold]>>> Status: [green]200 OK[/green][/bold]\n")

                time.sleep(1)

                print("Aguarde!\n")
                time.sleep(1)

                titulo_pagina = soup.find("title").text

                console.print("[bold]>>> Iniciando download...[/bold]\n")
                time.sleep(1)
                pag = resultado.text

                try:
                    inicio_salvar = time.perf_counter()
                    with open(f"downloaded/{titulo_pagina}.html", "w") as doc:
                        doc.write(pag)
                        console.print(
                            "[bold][green]>>> [/green]Download concluído.[/bold]\n"
                        )
                        doc.close()

                        fim_salvar = time.perf_counter()

                        total_salvar = fim_salvar - inicio_salvar

                        with open("log.txt", "a") as log:
                            log.write(
                                f"Velocidade de salvamento: {round(total_salvar)}s.\n\n"
                            )

                            log.close()
                            console.print(
                                "[green]>>> Relatório gerado com sucesso.[/green]\n"
                            )

                        time.sleep(2)

                except PermissionError:
                    console.print(
                        "[bold][red]>>> [/red]Operação não permitida.[/bold]\n"
                    )
                    nome_site = input("Digite um nome para salvar: ")
                    with open(f"{nome_site}.html", "w") as doc:
                        doc.write(pag)
                        console.print(
                            "[bold][green]>>>[/green] Download concluído.[/bold]\n"
                        )
                        doc.close()
                        time.sleep(2)

                db.execute("INSERT INTO historico VALUES (?, ?)", (titulo_pagina, link))
                db.commit()

                print("Pressione ENTER para continuar.\n")

                print("1. Abrir HTML\n")

                escolha_html = input(">>> ")
                print("\n")

                if escolha_html == "1":
                    print("Abrindo HTML... Pode demorar um pouco.\n")

                    print(resultado.text)
                print("\n")
        else:
            console.print("[bold][red]>>>[/red]Acesso negado.[/bold]\n")

            with open("log.txt", "a") as log:
                log.write(
                    f"Falha ao acessar site.\nUrl: {link}\nStatus: {resultado.status_code}\nVelocidade de requisição: {round(total)}s.\n"
                )
                log.close()

    elif escolha == "2":
        print("\033c", end="")
        print("Abrindo histórico...\n")
        time.sleep(1)
        print("\033c", end="")

        console.print("[bold]Histórico de downloads:[/bold]\n")

        print(db.execute("SELECT * FROM historico").fetchall())

        print("\n")

        print("Digite 'q' para voltar...\n")

        while True:
            escolha_2 = input(">>> ")
            print("\n")

            if escolha_2 == "q":
                print("\033c", end="")
                print("Voltando...\n")
                time.sleep(1)
                print("\033c", end="")
                break

            else:
                console.print("[bold][red]>>> Comando não definido.[/red][/bold]\n")

                time.sleep(1)

    elif escolha == "3":
        print("\033c", end="")
        break

    else:
        console.print("[bold][red]>>> Comando não definido.[/red][/bold]\n")


db.close()
