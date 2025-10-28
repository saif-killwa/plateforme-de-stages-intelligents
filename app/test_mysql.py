import pymysql

try:
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='',  # Remplace par ton mot de passe
        database='gestion_stages'
    )
    print("✅ Connexion MySQL réussie !")
    connection.close()
except Exception as e:
    print(f"❌ Erreur : {e}")