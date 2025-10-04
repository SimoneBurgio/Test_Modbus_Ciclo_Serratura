import time
import threading
from pymodbus.client import ModbusTcpClient as MBClient

login_effettuato = False

# --- CONFIGURAZIONE ---
PLC_IP = "192.168.1.202"
PLC_PORT = 502
INPUT_REGISTER_ADDRESS = 32800

#Uscite 4DO_P
OUTPUT_1, OUTPUT_2, OUTPUT_3, OUTPUT_4 = 32768, 32769, 32770, 32771
#Uscite 4DO_PN_2A
OUTPUT_5, OUTPUT_6, OUTPUT_7, OUTPUT_8 = 32780, 32781, 32782, 32783

utenti = {"Simone Burgio": {"id": "0F00B18F42", "out": OUTPUT_1},
          "Mario Roxy": {"id": "909ABF4F", "out": OUTPUT_2 },
          "Ganzo Frozo": {"id": "AD87B1AB", "out": OUTPUT_3}
          }


#Ciclo di scansione degli ingressi:
def input_scan(client):
    
    global login_effettuato
    
    while True:
            def scrivi(address):
                client.write_coil(address, True)
            def leggi(reg_address):
                pass

            try:
                result = client.read_input_registers(address=INPUT_REGISTER_ADDRESS, count=1)

                if result.isError():
                    print(f"Errore di lettura degli ingressi: {result}")
                else:
                    register_value = result.registers[0]
                if register_value < 7:
                    scrivi(OUTPUT_4)
                    
                else:
                    client.write_coil(OUTPUT_4, False)
                    login_effettuato = False
                    
                time.sleep(0.1)                  
            except Exception as e:
                print(f"Si è verificato un errore durante la lettura: {e}") 
            
      

def main():

    global login_effettuato

    with MBClient(PLC_IP, port=PLC_PORT) as client:
        if not client.connect():
            print(f"ERRORE: Connessione fallita con {PLC_IP}")
        else:
            print(f"Connessione con {PLC_IP} eseguita")

            scan_thread = threading.Thread(target=input_scan, args=(client,))
            scan_thread.start()

            while True:
                utente_trovato = False

                if not login_effettuato:
                    badge_id = input("Passa il badge o scrivi manualmente il tuo codice:\n ")

                    for key, value in utenti.items():

                        if value["id"] == badge_id:
                            print(f"\nBenvenuto {key}\n")
                            utente_trovato = True 
                            login_effettuato = True

                            client.write_coil(value["out"], True)
                            time.sleep(0.2)
                            client.write_coil(value["out"], False)

                    if not utente_trovato:
                        print("\nBadge non riconosciuto\n")

                else:
                    time.sleep(0.1)


if __name__ == "__main__":
    main()




        