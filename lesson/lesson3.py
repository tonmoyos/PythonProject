print("This is a mini program about a Python Lesson 3:")
print("_________________________________________________________________________________")



username=(input("Enter your User Name: "))
if username == "" and len(username) ==0:
  print("Please enter your User Name")
    
  print(username)
else:
    print("Your name is: " + username)  





    userpasswoprd=(input("Enter Your Password:"))
if userpasswoprd == " " and len(userpasswoprd) <= 0:
    print("Please enter your Password")
else:
    print("Your are logged in successfully")





userage=int(input("Enter your Age:"))
if userage == 0:
    print("Please enter your Age")
else:   
    print("Your age is: " + str(userage))  


usercountry=(input("Enter your Country: "))

userdateofbarth=(input("Enter your Date of Birth: "))
userphone=(input("Enter your Phone Number: "))
if len(userphone) == 11:
    print("Your phone number is valid")


print("_________________________________________________________________________________")
 
print("Your information is:")
print("This is your name:" + username )
print( "This is your password" + userpasswoprd)
print("Thank yor for using this programs and if you have any problems please contact us ")
print("This is your age:" + str(userage))
print("This is your country:" + usercountry)
print("This is your date of birth:" + userdateofbarth)





pemail=(input("Enter your Email:"))
problem=(input("Enter your Problem:"))
print("Thank you for share your problem we will  solve the provlem as soon as possible and we will contact you via your email: " + pemail)
    