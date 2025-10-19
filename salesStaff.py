from datetime import datetime
import qrcode
import os
from admin import Admin
from user import User

class SalesMan:
    def __init__(self, conn):
        self.conn = conn

    def track_inventory(self):
        admin = Admin(self.conn)
        admin.track_inventory()

    def make_receipt(self):
        purchase_items = ''
        total_price = 0.0
        all_items_details = [
            ['Purchase Receipt from Vintage Street Clothing Ltd.','','',''],
            ['Thankyou for your purchase!', '', '', ''],
            ['','','',''],
            ['Item Name', 'Description', 'Quantity', 'Price'],
        ]
        while True:
            try:
                item = int(input("Enter Item ID: "))
                query = self.conn.execute('SELECT ItemId,ItemDiscountedPrice,ItemName,ItemDescription,ItemQuantityLeft from Item WHERE ItemId = ?',[item])
                id = []
                for row in query:
                    for ele in row:
                        id.append(ele)

                if len(id) == 0:
                    print("Invalid Item ID")
                else:
                    while True:
                        quantity = int(input("Enter Quantity: "))
                        if quantity > int(id[4]):
                            print(f"Maximum Quantity Allowed: {id[4]}")
                        else:
                            break

                    total_price = total_price + float(id[1]) *float(quantity)
                    purchase_items = purchase_items + str(item) + ":" +str(quantity) + ","
                    all_items_details.append([id[2],id[3],quantity,id[1]])
                    self.conn.execute('''UPDATE Item SET ItemQuantityLeft=? WHERE ItemId =? ''',
                                      [int(id[4]) - quantity, item])

                next_item = input("Do you want to add another item? [Y/N]: ")
                if next_item.lower() == 'n':
                    break
            except:
                print("Invalid Input")

        all_items_details.append(['','','Total Price:',total_price])

        today = datetime.now()
        today_date = datetime.strptime(today.strftime("%Y-%m-%d %H:%M:%S"), '%Y-%m-%d %H:%M:%S')
        all_items_details.append(['Purchase Date', today_date])

        self.conn.execute('''
                INSERT INTO 
                Purchase (Items,TotalPrice,PurchaseDate) 
                VALUES (?,?,?)
                ''', [purchase_items, total_price, today_date])

        self.conn.commit()

        purchase_id = self.conn.execute('''SELECT max(PurchaseId) FROM Purchase;''')
        purchae_id_ = 0
        for row in purchase_id:
            purchae_id_ = row[0]
        all_items_details.append(['Purchase ID', purchae_id_])

        if not (os.path.exists('./PurchaseQRCodes')):
            os.mkdir('./PurchaseQRCodes')

        img = qrcode.make(str(purchae_id_)+","+"Purchase")
        img.save(f'./PurchaseQRCodes/{purchae_id_}.png')

        print(f"Transaction Added Successfully with ID: {purchae_id_}")
        print(f"Barcode image can be found at: ./PurchaseQRCodes/{purchae_id_}.png'")
        user = User(conn=self.conn)
        user.report(purchae_id_, all_items_details, './PurchaseReceipts')

    def return_receipt(self):
        return_items = ''
        total_price = 0.0
        all_items_details = [
            ['Return Receipt', '', '', ''],
            ['Item Name', 'Description', 'Quantity', 'Price'],
            ['', '', '', '']
        ]
        while True:
            try:
                item = int(input("Enter Item ID: "))
                query = self.conn.execute(
                    'SELECT ItemId,ItemDiscountedPrice,ItemName,ItemDescription,ItemQuantityLeft from Item WHERE ItemId = ?',
                    [item])
                id = []
                for row in query:
                    for ele in row:
                        id.append(ele)

                if len(id) == 0:
                    print("Invalid Item ID")
                else:
                    quantity = int(input("Enter Quantity: "))
                    total_price = total_price + float(id[1]) * float(quantity)
                    return_items = return_items + str(item) + ":" + str(quantity) + ","
                    all_items_details.append([id[2], id[3], quantity, id[1]])
                    self.conn.execute('''UPDATE Item SET ItemQuantityLeft=? WHERE ItemId =? ''',
                                      [int(id[4]) + quantity, item])

                next_item = input("Do you want to add another item? [Y/N]: ")
                if next_item.lower() == 'n':
                    break
            except:
                print("Invalid Input")

        all_items_details.append(['', '', 'Total Price:', total_price])

        today = datetime.now()
        today_date = datetime.strptime(today.strftime("%Y-%m-%d"), '%Y-%m-%d')

        self.conn.execute('''
                        INSERT INTO 
                        Return (Items,TotalPrice,ReturnDate) 
                        VALUES (?,?,?)
                        ''', [return_items, total_price, today_date])

        self.conn.commit()

        return_id = self.conn.execute('''SELECT max(ReturnId) FROM Return;''')
        return_id_ = 0
        for row in return_id:
            return_id_ = row[0]

        if not (os.path.exists('./ReturnQRCodes')):
            os.mkdir('./ReturnQRCodes')

        img = qrcode.make(str(return_id_)+","+"Return")
        img.save(f'./ReturnQRCodes/{return_id_}.png')

        print(f"Transaction Added Successfully with ID: {return_id_}")
        print(f"Barcode image can be found at: ./ReturnQRCodes/{return_id_}.png'")
        user = User(conn=self.conn)
        user.report(return_id_, all_items_details, './ReturnReceipts')
