import sqlite3

conn = sqlite3.connect('ShopManagement.db')

conn.execute('''CREATE TABLE IF NOT EXISTS User
         (UserEmail TEXT PRIMARY KEY,
         UserPassword TEXT NOT NULL,
         UserName TEXT NOT NULL,
         UserAddress TEXT NOT NULL,
         UserPhoneNumber TEXT NOT NULL,
         UserType TEXT NOT NULL);''')

conn.execute('''CREATE TABLE IF NOT EXISTS Item
         (ItemId INTEGER PRIMARY KEY AUTOINCREMENT,
         ItemName TEXT NOT NULL,
         ItemDescription TEXT NOT NULL,
         ItemQuantity INTEGER NOT NULL,
         ItemQuantityLeft INTEGER NOT NULL,
         ItemPrice REAL NOT NULL,
         ItemDiscountedPrice REAL NOT NULL
         );''')

conn.execute('''CREATE TABLE IF NOT EXISTS Cart
         (CartId INTEGER PRIMARY KEY AUTOINCREMENT,
         UserEmail TEXT UNIQUE,
         Items TEXT NOT NULL,
         FOREIGN KEY (UserEmail) REFERENCES User (UserEmail) 
         );''')

conn.execute('''CREATE TABLE Purchase
         (PurchaseId INTEGER PRIMARY KEY AUTOINCREMENT,
         Items TEXT NOT NULL,
         TotalPrice REAL NOT NULL,
         PurchaseDate Text NOT NULL
         );''')

conn.execute('''CREATE TABLE IF NOT EXISTS Return
         (ReturnId INTEGER PRIMARY KEY AUTOINCREMENT,
         Items TEXT NOT NULL,
         TotalPrice REAL NOT NULL,
         ReturnDate Text NOT NULL
         );''')

users = [
        ('abc@gmail.com', '12345', 'John','ABC','07456738936','registereduser'),
        ('xyz@gmail.com', '123456', 'Ellen','HHHD','07728928262','registereduser'),
        ('admin@gmail.com', 'admin', 'Mark', 'ABC', '07353839731','adminstaff'),
        ('sales1@gmail.com', 'sales1', 'Bill', 'ABC', '07937839267','salestaff'),
        ('sales2@gmail.com', 'sales2', 'Mike', 'ABC', '07282927282','salestaff')
]

items = [
        (1, 'T-shirt', 'casual',10,10,50,45),
        (2, 'Sweater', 'baggy',15,10,100,100),
        (3, 'Coat', 'formal', 18,10,130,110),
        (4, 'Jeans', 'plain', 30,10,60,60),
        (5, 'Socks', 'colourful', 50,40,10,9)
]


conn.executemany('INSERT INTO User VALUES(?,?,?,?,?,?);', users)
conn.executemany('INSERT INTO Item VALUES(?,?,?,?,?,?,?);', items)

conn.commit()
conn.close()