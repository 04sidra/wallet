import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="sidraql",
    database="wallet_db"
)
cursor = conn.cursor()
def create_wallet(name):
    cursor.execute("INSERT INTO users(name) VALUES (%s)", (name,))
    conn.commit()
    print("Wallet created successfully!")

def add_money(user_id, amount):
    cursor.execute("UPDATE users SET wallet_balance = wallet_balance + %s WHERE user_id = %s",
                   (amount, user_id))
    conn.commit()

    cursor.execute("""
        INSERT INTO transactions(sender_id, receiver_id, amount, txn_type)
        VALUES (%s, %s, %s, %s)
    """, (None, user_id, amount, "ADD"))
    conn.commit()

    print("Amount added successfully!")


def send_money(sender, receiver, amount):
    cursor.execute("SELECT wallet_balance FROM users WHERE user_id = %s", (sender,))
    bal = cursor.fetchone()

    if not bal:
        print("Sender does not exist!")
        return

    if bal[0] < amount:
        print("❌ Not enough balance. Transaction failed.")
        return

    cursor.execute(
        "UPDATE users SET wallet_balance = wallet_balance - %s WHERE user_id = %s",
        (amount, sender))

    cursor.execute(
        "UPDATE users SET wallet_balance = wallet_balance + %s WHERE user_id = %s",
        (amount, receiver))
    conn.commit()

    cursor.execute("""
        INSERT INTO transactions(sender_id, receiver_id, amount, txn_type)
        VALUES (%s, %s, %s, %s)
    """, (sender, receiver, amount, "SEND"))
    conn.commit()

    print("Money sent successfully!")

def check_balance(user_id):
    cursor.execute("SELECT name, wallet_balance FROM users WHERE user_id = %s", (user_id,))
    data = cursor.fetchone()

    if not data:
        print("User not found!")
        return

    print(f"\nUser: {data[0]}")
    print(f"Wallet Balance: ₹{data[1]}\n")

def view_history(user_id):
    cursor.execute("""
        SELECT * FROM transactions
        WHERE sender_id = %s OR receiver_id = %s
        ORDER BY date DESC
    """, (user_id, user_id))
    rows = cursor.fetchall()

    print("\n===== TRANSACTION HISTORY =====")
    if not rows:
        print("No transactions found.")
        return

    for r in rows:
        print(f"ID: {r[0]}, Sender: {r[1]}, Receiver: {r[2]}, Amount: ₹{r[3]}, "
              f"Type: {r[4]}, Date: {r[5]}")
    print("================================\n")

while True:
    print("\n====== DIGITAL WALLET SYSTEM ======")
    print("1. Create Wallet")
    print("2. Add Money")
    print("3. Send Money")
    print("4. Check Balance")
    print("5. View Transaction History")
    print("6. Exit")

    choice = input("Enter choice: ")

    if choice == "1":
        name = input("Enter user name: ")
        create_wallet(name)

    elif choice == "2":
        user_id = int(input("Enter User ID: "))
        amount = float(input("Enter Amount: "))
        add_money(user_id, amount)

    elif choice == "3":
        sender = int(input("Sender User ID: "))
        receiver = int(input("Receiver User ID: "))
        amount = float(input("Enter Amount: "))
        send_money(sender, receiver, amount)

    elif choice == "4":
        user_id = int(input("Enter User ID: "))
        check_balance(user_id)

    elif choice == "5":
        user_id = int(input("Enter User ID: "))
        view_history(user_id)

    elif choice == "6":
        print("Goodbye!")
        break

    else:
        print("Invalid choice! Try again.")

cursor.close()
conn.close()
