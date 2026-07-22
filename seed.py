from werkzeug.security import generate_password_hash
from db import init_db, get_connection

TEST_USERNAME = "medico.teste"
TEST_PASSWORD = "senha123"


def run():
    init_db()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM usuarios WHERE username = ?", (TEST_USERNAME,))
    if cur.fetchone() is None:
        cur.execute(
            "INSERT INTO usuarios (username, password_hash) VALUES (?, ?)",
            (TEST_USERNAME, generate_password_hash(TEST_PASSWORD)),
        )
        conn.commit()
        print("usuario de teste criado: %s / %s" % (TEST_USERNAME, TEST_PASSWORD))
    else:
        print("usuario de teste ja existe")
    conn.close()


if __name__ == "__main__":
    run()
