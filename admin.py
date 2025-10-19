from datetime import datetime
from registration import registerUser
from user import User

class Admin:
    def __init__(self,conn):
        self.conn = conn

    def add_item(self):
        try:
            name = input("Enter Item Name: ")
            description = input("Enter Item Description: ")
            quantity = int(input("Enter Item Quantity: "))
            price = float(input("Enter Item Price: "))
            discount = float(input("Enter discount percentahe: (0.0 - 100.0): "))
            self.conn.execute('''
            INSERT INTO Item (ItemName, ItemDescription, ItemQuantity, ItemQuantityLeft, ItemPrice, ItemDiscountedPrice) 
            VALUES (?,?,?,?,?,?);
            ''',[name,description,quantity,quantity,price, float(price -(discount*price))])
            self.conn.commit()
            print("Item Inserted Successfully")
        except:
            print("Invalid Entry")

    def remove_item(self,id):
        self.conn.execute('''
        DELETE FROM Item WHERE ItemId =?;
        ''',[id])
        self.conn.commit()
        print("Item Deleted Successfully!")

    def update_item(self,id):
        try:
            update_choice = int(input("What do you want to update?\n1) Name \n2) Description \n3) Price \n4) Add Quantity\n5) Delete Quantity"))
            if update_choice == 1:
                name = input("Enter Item Name:")
                self.conn.execute('''UPDATE Item SET ItemName =? WHERE ItemId =? ''',[name,id])
                self.conn.commit()

            elif update_choice == 2:
                desc = input("Enter Item Description:")
                self.conn.execute('''UPDATE Item SET ItemDescription =? WHERE ItemId =? ''',[desc,id])
                self.conn.commit()

            elif update_choice == 3:
                price = float(input("Enter Item Price:"))
                self.conn.execute('''UPDATE Item SET ItemPrice =?, ItemDiscountedPrice=? WHERE ItemId =? ''',[price,price,id])
                self.conn.commit()

            elif update_choice == 4 or update_choice == 5:
                existing_quantity = self.conn.execute('SELECT ItemQuantity,ItemQuantityLeft FROM Item WHERE ItemId=?',[id])
                item_quantity = 0
                item_quantity_left= 0
                for row in existing_quantity:
                    item_quantity =row[0]
                    item_quantity_left = row[1]

                quantity = int(input("Enter Item Quantity:"))
                if update_choice == 4:
                    self.conn.execute('''UPDATE Item SET ItemQuantity =?, ItemQuantityLeft=? WHERE ItemId =? ''',[int(item_quantity)+quantity,int(item_quantity_left)+quantity,id])
                else:
                    if (int(item_quantity_left) - quantity <0):
                        print("Can't set item quantity less than zero")
                    else:
                        self.conn.execute('''UPDATE Item SET  ItemQuantityLeft=? WHERE ItemId =? ''',
                                      [int(item_quantity_left) - quantity, id])

                self.conn.commit()


            else:
                print("Invalid Choice")
        except:
            print("Invalid Choice")


    def manage_items(self):
        while True:
            try:
                choice = int(input("1) ADD Items\n2) Remove Items\n3) Edit Items\n4) Exit\n>>"))
                if choice == 1:
                    self.add_item()
                    break
                elif choice == 2:
                    id = int(input("Enter Item Id: "))
                    self.remove_item(id)
                    break
                elif choice == 3:
                    id = int(input("Enter Item Id: "))
                    self.update_item(id)
                    break
                elif choice == 4:
                    break
                else:
                    raise Exception
            except:
                print("Invalid Choice")

    def sales_review(self):
        purchases = self.conn.execute('SELECT * FROM Purchase')
        print("All Sales Purchase Details:")
        print("{:>20} {:>50} {:>20} {:>20}".format('Item Name', 'Item Description', 'Item Quantity', 'Item Price'))
        total_price = 0

        for row in purchases:
            items = row[1]
            items_mapping = {}
            items_list = items.split(",")
            for i in items_list[0:len(items_list) - 1]:
                items_mapping[i.split(":")[0]] = i.split(":")[1]


            for key in items_mapping:
                query = self.conn.execute(''' SELECT ItemName,ItemDescription,ItemDiscountedPrice 
                                FROM Item WHERE ItemId =?;''', [int(key)])


                for row in query:
                    total_price = total_price + float( float(row[2]) * float(items_mapping[key]))
                    print("{:>20} {:>50} {:>20} {:>20}".format(row[0], row[1], items_mapping[key], row[2]))

        print("{:>20} {:>50} {:>20} {:>20}".format('', '', 'Total Price', total_price))

    def generate_report(self):
        purchases = self.conn.execute('SELECT * FROM Purchase;')
        returns = self.conn.execute('SELECT * FROM Return;')
        all_sales = [
                     ['All Purchases:','','',''],
                     ['','','',''],
                     ['Item Name', 'Item Description', 'Item Quantity', 'Item Price']
                     ]
        total_purchase_price = 0

        for row in purchases:
            items = row[1]
            items_mapping = {}
            items_list = items.split(",")
            for i in items_list[0:len(items_list) - 1]:
                items_mapping[i.split(":")[0]] = i.split(":")[1]

            for key in items_mapping:
                query = self.conn.execute(''' SELECT ItemName,ItemDescription,ItemDiscountedPrice 
                                        FROM Item WHERE ItemId =?;''', [int(key)])

                for row in query:
                    total_purchase_price = total_purchase_price + float(float(row[2]) * float(items_mapping[key]))
                    all_sales.append([row[0], row[1], items_mapping[key], row[2]])

        all_sales.append(['', '', 'Total Purchase Price', total_purchase_price])

        all_sales.append(
            ['', '', '', '']
        )
        all_sales.append(
            ['All Sales:', '', '', '']
        )
        all_sales.append(
            ['', '', '', '']
        )
        all_sales.append(
            ['Item Name', 'Item Description', 'Item Quantity', 'Item Price']
        )

        total_return_price = 0

        for row in returns:
            items = row[1]
            items_mapping = {}
            items_list = items.split(",")
            for i in items_list[0:len(items_list) - 1]:
                items_mapping[i.split(":")[0]] = i.split(":")[1]

            for key in items_mapping:
                query = self.conn.execute(''' SELECT ItemName,ItemDescription,ItemDiscountedPrice 
                                                FROM Item WHERE ItemId =?;''', [int(key)])

                for row in query:
                    total_return_price = total_return_price + float(float(row[2]) * float(items_mapping[key]))
                    all_sales.append([row[0], row[1], items_mapping[key], row[2]])

        all_sales.append(['', '', 'Total Return Price', total_return_price])

        all_sales.append(['','','',''])
        all_sales.append(['Total Amount: ',total_purchase_price,'-',total_return_price])
        all_sales.append(['','','=',total_purchase_price - total_return_price])
        today = datetime.now()
        today_date = today.strftime("%Y-%m-%d")
        file_name = 'sales_data' + today_date
        user = User(self.conn)
        user.report(file_name,all_sales,'./SalesReport')


    def popular_items(self):
        purchases = self.conn.execute('SELECT * FROM Purchase;')
        items = self.conn.execute('SELECT ItemId from Item;')


        items_mapping = {}
        for row in items:
            items_mapping[int(row[0])] = 0


        for row in purchases:
            items = row[1]
            items_list = items.split(",")
            for i in items_list[0:len(items_list) - 1]:
                items_mapping[int(i.split(":")[0])] = items_mapping[int(i.split(":")[0])] + 1

        sorted_items = sorted(items_mapping.items(), key=lambda kv:(kv[1], kv[0]))
        print("Popular Items in Ascending Order:")
        print("{:>20} {:>50}".format("Item Name","Item Description"))

        for i in range(len(sorted_items)-1,-1,-1):
            query = self.conn.execute('SELECT * FROM Item WHERE ItemId =?',[sorted_items[i][0]])
            for row in query:
                print("{:>20} {:>50}".format(row[1], row[2]))


    def make_offers(self):
        try:
            id = int(input("Enter Item Id: "))
            item = self.conn.execute('SELECT ItemPrice FROM Item WHERE ItemId = ?',[id])
            item_price = 0
            for r in item:
                item_price = r[0]

            discount = int(input("Enter Discounted Percentage (0.0-100.0): "))
            self.conn.execute('''
            UPDATE Item SET ItemDiscountedPrice = ? WHERE ItemId = ?
            ''',[float(item_price) - float((float(discount/100)*float(item_price))), id ])
            self.conn.commit()
            item = self.conn.execute('SELECT * FROM Item WHERE ItemId = ?', [id])
            for r in item:
                print("Item Updated Details:")
                print("Item Name:",r[1])
                print("Item Description: ",r[2])
                print("Item Price: ",r[5])
                print("Item Discounted Price: ",r[6])
            print("Offer Applied Successfully!")


        except:
            print("Invalid Input")


    def track_inventory(self):
        items_details = self.conn.execute('SELECT * FROM Item')
        print("All Items Details In Inventory:")
        print("{:>20} {:>50} {:>20} {:>20}".format('Item Name', 'Item Description', 'Item Quantity', 'Item Price'))
        total_price = 0

        for row in items_details:
            items = row[0]

            query = self.conn.execute(''' SELECT ItemName,ItemDescription,ItemDiscountedPrice ,ItemQuantityLeft
                                        FROM Item WHERE ItemId =?;''', [int(items)])

            for row in query:
                total_price = total_price + float(float(row[2]) * float(row[3]))
                print("{:>20} {:>50} {:>20} {:>20}".format(row[0], row[1], row[3], row[2]))

        print("{:>20} {:>50} {:>20} {:>20}".format('', '', 'Total Price', total_price))

    def remove_staff(self,id):
        self.conn.execute('''
                DELETE FROM User WHERE UserEmail =?;
                ''', [id])
        self.conn.commit()
        print("Staff Member Deleted Successfully!")


    def manage_sales_staff(self):
        while True:
            try:
                choice = int(input("1) ADD Staff\n2) Remove Staff\n3) Exit\n>>"))
                if choice == 1:
                    registerUser(self.conn,'salestaff')
                    break
                elif choice == 2:
                    email = input("Enter Staff Email: ")
                    self.remove_staff(email)
                    break
                elif choice == 3:
                    break
                else:
                    raise Exception
            except:
                print("Invalid Choice")

