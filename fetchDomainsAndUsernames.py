from dotenv import get_key
from sqlalchemy import text,create_engine
def fetchData(UUID):
    connection = create_engine(get_key('./.env',key_to_get="USERS_connection_string")).connect()
    query=text(f"SELECT * FROM VAULT WHERE VAULT_UUID='{UUID}'")
    data = connection.execute(query).fetchall()
    domains = {}
    for i in data:
        if domains.get(i[-1],-90)==-90:
            domains[i[-1]]=[[i[1],bytes(i[2])]]
        else:
            domains[i[-1]].append([i[1],bytes(i[2])])
    return domains
fetchData("d0ba9a08-15ad-4c94-8f56-b9f0f535e37a")