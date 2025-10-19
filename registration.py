import re

def registerUser(conn,user):
    query = '''SELECT UserEmail FROM User WHERE UserType=?;'''
    all_emails = conn.execute(query,[user])
    emails_list = []
    for row in all_emails:
        emails_list.append(row[0])

    name = input("Enter your Name: ")
    email_regex = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    while True:
        email = input("Enter your email: ")

        if (re.fullmatch(email_regex, email)) and (email not in emails_list):
            break
        else:
            print("Invalid Email or Email is already Registered")

    while True:
        password = input("Enter your password: ")
        if len(password) <= 4:
            print("Password Must be atleast 5 Letters")
        else:
            break

    address = input("Enter your Address: ")
    phoneNumber = input("Enter your Phone Number: ")
    userType = user

    sql = ''' INSERT INTO User(UserEmail,UserPassword,UserName,UserAddress,UserPhoneNumber,UserType)
                              VALUES(?,?,?,?,?,?) '''
    conn.execute(sql, [email, password, name, address, phoneNumber, userType])
    conn.commit()

    print("User Successfully Registered")