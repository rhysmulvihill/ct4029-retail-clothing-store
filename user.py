from datetime import datetime
import qrcode
import os
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table
import cv2

class User:
    def __init__(self,conn):
        self.conn = conn

    def return_item(self,id,quantity):
        item = self.conn.execute('''
        SELECT ItemQuantity,ItemQuantityLeft,ItemName,ItemDescription,ItemDiscountedPrice FROM Item
        WHERE ItemId = ?;
        ''', [id])
        itemquantity = 0
        itemquantityleft = 0
        details = []
        for row in item:
            itemquantity = row[0]
            itemquantityleft = row[1]
            for e in row:
                details.append(e)


        if itemquantity ==0 and itemquantityleft == 0:
            print("Invalid Item Id")
            return

        data = [
            ['Item Name','Item Description','Quantity','Price'],
            [details[2],details[3],quantity,details[4]],
            ['','','Total Price',float(quantity)*float(details[4])]
        ]
        self.conn.execute('''
        UPDATE Item SET ItemQuantity = ?,ItemQuantityLeft =?
        WHERE ItemId = ?;
        ''', [int(itemquantity) + int(quantity),int(itemquantityleft)+int(quantity),id])

        today = datetime.now()
        today_date = datetime.strptime(today.strftime("%Y-%m-%d %H:%M:%S"), '%Y-%m-%d %H:%M:%S')

        self.conn.execute('''
                INSERT INTO 
                Return (Items,TotalPrice,ReturnDate) 
                VALUES (?,?,?)
                ''', [str(id)+":"+str(quantity),float(quantity)*float(details[4]) , today_date])

        self.conn.commit()

        return_id = self.conn.execute('''SELECT max(ReturnId) FROM Return;''')
        return_id_ = 0
        for row in return_id:
            return_id_ = row[0]

        if not(os.path.exists('./ReturnQRCodes')):
            os.mkdir('./ReturnQRCodes')

        img = qrcode.make(str(return_id_)+","+"Return")
        img.save(f'./ReturnQRCodes/{return_id_}.png')

        print(f"Transaction Added Successfully with ID: {return_id_}")
        print(f"Barcode image can be found at: ./ReturnQRCodes/{return_id_}.png'")
        self.report(return_id_,data,'./ReturnReceipts')



    def read_file(self,path):
        image = cv2.imread(path)
        detector = cv2.QRCodeDetector()
        data, vertices_array, binary_qrcode = detector.detectAndDecode(image)
        if vertices_array is not None:
            print(data.split(",")[1])
            if data.split(",")[1] == "Return":
                self.read_transaction(int(data.split(",")[0]),2)
            else:
                self.read_transaction(int(data.split(",")[0]),1)
        else:
            print("Invalid Path or Error While reading file!")



    def read_transaction(self,id,type):
        if type == 1:
            query = self.conn.execute('SELECT Items,TotalPrice,PurchaseDate FROM Purchase WHERE PurchaseId= ?',[id])
        else:
            query = self.conn.execute('SELECT Items,TotalPrice,ReturnDate FROM Return WHERE ReturnId= ?', [id])

        items = ''
        for row in query:
            items = row[0]
        if items == '':
            print("Invalid Transaction ID")
            return

        items_mapping= {}
        items_list = items.split(",")
        for i in items_list[0:len(items_list) - 1]:
            items_mapping[i.split(":")[0]] = i.split(":")[1]

        print("Purchase Details:")
        print("{:>20} {:>50} {:>20} {:>20}".format('Item Name', 'Item Description', 'Item Quantity', 'Item Price'))
        for key in items_mapping:
            query = self.conn.execute(''' SELECT ItemName,ItemDescription,ItemDiscountedPrice 
                    FROM Item WHERE ItemId =?;''', [int(key)])

            for row in query:
                print("{:>20} {:>50} {:>20} {:>20}".format(row[0], row[1], items_mapping[key], row[2]))

    def report(self,id,data,path):
        if not(os.path.exists(path)):
            os.mkdir(path)

        document = SimpleDocTemplate(f"{path}/{id}.pdf", pagesize=A4)
        items = []
        t = Table(data)
        items.append(t)
        document.build(items)
        print(f"Report Created at {path}/{id}.pdf")

    def purchase_items(self,email):
        query = self.conn.execute('''
                SELECT * FROM Cart 
                WHERE UserEmail = ?;
                ''', [email])
        items = ''
        for row in query:
            items = row[2]

        if items == '':
            print("No Items in the Cart")
            return

        items_mapping = {}
        items_list = items.split(",")
        for i in items_list[0:len(items_list) - 1]:
            items_mapping[i.split(":")[0]] = i.split(":")[1]

        total_price = 0.0
        all_items_details = [['Purchase Receipt from Vintage Street Clothing Ltd.','','',''],
                             ['Thankyou for your purchase!','','',''],
                             ['','','',''],
                             ['Item Name', 'Description', 'Quantity','Price']]
        for key in items_mapping:
            Item_quantity = 0
            Item_price = 0.0
            remaining_quantity = self.conn.execute('''
                        SELECT ItemQuantityLeft,ItemDiscountedPrice,ItemName,ItemDescription FROM Item WHERE ItemId=?;
                        ''', [int(key)])
            for row in remaining_quantity:
                Item_quantity = int(row[0])
                Item_price = float(row[1])
                all_items_details.append([row[2],row[3],items_mapping[key],row[1]])

            total_price = total_price + Item_price * int(items_mapping[key])

            self.conn.execute('''
                            UPDATE Item SET ItemQuantityLeft = ?
                            WHERE ItemId = ?;
                            ''', [Item_quantity - int(items_mapping[key]), int(key)])
            self.conn.commit()

        all_items_details.append(['','','Total Price',total_price])
        today = datetime.now()
        today_date = datetime.strptime(today.strftime("%Y-%m-%d %H:%M:%S"), '%Y-%m-%d %H:%M:%S')
        all_items_details.append(['Purchase Date', today_date])

        self.conn.execute('''
        INSERT INTO 
        Purchase (Items,TotalPrice,PurchaseDate) 
        VALUES (?,?,?)
        ''',[items,total_price,today_date])

        self.conn.execute('''
        UPDATE Cart SET Items = ''
        WHERE UserEmail =?
        ''',[email])

        self.conn.commit()



        purchase_id = self.conn.execute('''SELECT max(PurchaseId) FROM Purchase;''')
        purchae_id_ = 0
        for row in purchase_id:
            purchae_id_ = row[0]
        all_items_details.append(['Purchase ID', purchae_id_])

        if not(os.path.exists('./PurchaseQRCodes')):
            os.mkdir('./PurchaseQRCodes')

        img = qrcode.make(str(purchae_id_)+","+"Purchase")
        img.save(f'./PurchaseQRCodes/{purchae_id_}.png')

        print(f"Transaction Added Successfully with ID: {purchae_id_}")
        print(f"Barcode image can be found at: ./PurchaseQRCodes/{purchae_id_}.png'")
        self.report(purchae_id_,all_items_details,'./PurchaseReceipts')



    def view_cart(self,email):
        query = self.conn.execute('''
        SELECT * FROM Cart 
        WHERE UserEmail = ?;
        ''', [email])
        items = ''
        for row in query:
            items = row[2]

        items_mapping = {}
        # print(items)
        items_list = items.split(",")
        for i in items_list[0:len(items_list)-1]:
            items_mapping[i.split(":")[0]] = i.split(":")[1]

        print("Cart Details:")
        print("{:>20} {:>50} {:>20} {:>20}".format('Item Name','Item Description','Item Quantity','Item Price'))
        for key in items_mapping:
            query = self.conn.execute(''' SELECT ItemName,ItemDescription,ItemDiscountedPrice 
            FROM Item WHERE ItemId =?;''',[int(key)])

            for row in query:
                print("{:>20} {:>50} {:>20} {:>20}".format(row[0], row[1], items_mapping[key], row[2]))





    def select_item(self,item_code =-1,item_name= "", email=""):
        item_details = []
        if item_name == "":
            query = '''SELECT * FROM Item WHERE ItemId=?;'''
            match_item = self.conn.execute(query, [item_code])
        else:
            query = '''SELECT * FROM Item WHERE ItemName=?;'''
            match_item = self.conn.execute(query, [item_name])

        for row in match_item:
            for ele in row:
                item_details.append(ele)

        if len(item_details) == 0:
            print("The requested Item Does Not Exist")
        else:
            print(f"Item Details:\n\tName: {item_details[1]} \n\tDescription: {item_details[2]}")
            while True:
                try:
                    quantity = int(input("Please choose Quantity: "))
                    if quantity <= int(item_details[4]):
                        break
                    if quantity == 0:
                        print("Quantity Can't be Zero")
                    else:
                        raise Exception
                except:
                    print("Either invalid Quantity or The requested quantity is not available!")
                    print(f"Maximum Quantity Allowed is: {item_details[4]}")


            cart_items = ''
            cart_selection = self.conn.execute('''
            SELECT CartId,Items FROM Cart WHERE UserEmail=?;
            ''',[email])
            is_cart_exist = False
            for row in cart_selection:
                is_cart_exist = True
                cart_items = row[1]

            if is_cart_exist:
                self.conn.execute('''
                UPDATE Cart
                    SET Items = ?
                    WHERE UserEmail = ?;
                ''', [cart_items + str(item_details[0]) + ":"+ str(quantity) + ",", email])
                self.conn.commit()

            else:
                self.conn.execute('''
                                INSERT INTO Cart (UserEmail,Items) 
                                VALUES (?,?);
                                ''', [email, str(item_details[0]) + ":"+ str(quantity) + ","])
                self.conn.commit()

            print(
                f"Item {item_details[1]} Added Successfully.\nQuantity Chosen: {quantity} Available Quantity: {item_details[4]}")

