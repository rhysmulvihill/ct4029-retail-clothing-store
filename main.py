import sqlite3
from user import User
from admin import Admin
from salesStaff import SalesMan
from registration import registerUser

def login(conn):
    type = ['registereduser', 'salestaff', 'adminstaff']
    userType = ""
    while True:
        try:
            user = int(input("Choose User Type:\n1) User Login \n2) Sales Staff\n3) Admin Staff\n>>"))
            if user in [1, 2, 3]:
                userType = type[user - 1]
                break
            else:
                raise Exception
        except:
            print("Invalid Choice! Please try Again")

    email = input("Enter your Email: ")
    password = input("Enter your Password: ")

    query = '''SELECT * FROM User 
            WHERE UserEmail = ? AND 
            UserPassword = ? AND
            UserType = ?
            ;'''
    user = conn.execute(query, [email, password, userType])
    user_details = []
    for row in user:
        for element in row:
            user_details.append(element)

    if len(user_details) == 0:
        print("Invalid Login Details!!")
    else:
        user_choices = "Choose:\n1) Select an Item\n2) View Cart\n3) Purchase Items in Cart\n4) Read Old Transaction\n5) Return Item\n6) Quit\n>>"
        admin_choice = "Choose:\n1) Manage Items\n2) Review Sales Data\n3) Generate Reports\n4) Track Popular Items\n5) Make Offers\n6) Track Inventory\n7) Manage Sales Staff\n8) Quit\n>>"
        sales_man_choice = "Choose:\n1) Track Inventory \n2) Make Invoice\n3) Return Item\n4) Quit\n>>"
        if userType == type[0]:
            user = User(conn)
            while True:
                print(user_choices,end='')
                try:
                    action = int(input(""))
                    if action == 1:
                        while True:
                            try:
                                item_choice = int(input("Please Choose:\n1) Item ID\n2) Item Name\n>>"))
                                if item_choice == 1:
                                    code = int(input("Enter Item ID:"))
                                    user.select_item(item_code=code, item_name='', email = email)
                                    break
                                elif item_choice == 2:
                                    name = input("Enter Item Name:")
                                    user.select_item(item_code=-1, item_name=name, email = email)
                                    break

                                else:
                                    raise Exception
                            except:
                                print("Invalid Input")

                    elif action == 2:
                        user.view_cart(email)

                    elif action == 3:
                        user.purchase_items(email)

                    elif action == 4:
                        while True:
                            try:
                                type = int(input("1) Purchase Transaction 2) Return Transaction"))
                                if type in [1,2]:
                                    break
                                else:
                                    raise Exception
                            except:
                                print("Invalid Choice!")

                        choices = "1) Transaction ID\n2) Transaction File\n>>"
                        while True:
                            print(choices,end='')
                            try:
                                read_transaction = int(input())
                                if read_transaction == 1:
                                    id = int(input("Enter Transaction ID:"))
                                    user.read_transaction(id,type)
                                    break
                                elif read_transaction == 2:
                                    path = input("Enter file Path: ")
                                    user.read_file(path)
                                    break
                                else:
                                    raise Exception
                            except:
                                print("Invalid Choice!")



                    elif action ==5:
                        while True:
                            try:
                                id = int(input("Enter Id:"))
                                quantity =int(input("Enter quantity:"))
                                user.return_item(id,quantity)
                                break
                            except:
                                print("Invalid details")

                    elif action == 6:
                        return ""
                    else:
                        raise Exception
                except:
                    print("Invalid Choice")

        elif userType == type[1]:
            sales_man = SalesMan(conn)
            while True:
                try:
                    choice = int(input(sales_man_choice))
                    if choice == 1:
                        sales_man.track_inventory()
                    elif choice == 2:
                        sales_man.make_receipt()
                    elif choice == 3:
                        sales_man.return_receipt()
                    elif choice ==4:
                        return ""
                    else:
                        raise Exception
                except:
                    print("Invalid Choice!!")
        elif userType == type[2]:
            admin = Admin(conn)
            while True:
                try:
                    choice = int(input(admin_choice))
                    if choice == 1:
                        admin.manage_items()
                        ee = conn.execute('select * from Item')
                        for r in ee:
                            print(r)

                    elif choice == 2:
                        admin.sales_review()

                    elif choice == 3:
                        admin.generate_report()

                    elif choice == 4:
                        admin.popular_items()

                    elif choice == 5:
                        admin.make_offers()

                    elif choice == 6:
                        admin.track_inventory()

                    elif choice == 7:
                        admin.manage_sales_staff()

                    elif choice ==8:
                        return ""
                    else:
                        raise Exception

                except:
                    print("Invalid Choice")


def main():
    conn = sqlite3.connect('ShopManagement.db')
    print("*" * 43)
    print("\tWelcome to Cloth Management System!")
    print("*"*43)
    while True:
        try:
            account = int(input("1)Create an Account \n2)Login\n3)Quit\n>>"))
            if account == 1:
                registerUser(conn,'registereduser')
            elif account == 2:
                action = login(conn)
                if action == "":
                    print("Thank You For Using Our System!")
                    break
            elif account == 3:
                print("Thank You For Using Our System!")
                break
            else:
                raise Exception
        except:
            print("Invalid Choice! Please Try Again")

if __name__ == "__main__":
    main()