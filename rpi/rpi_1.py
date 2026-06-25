import hashlib

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Функция для проверки существующего логина
def check_login_exists(login):
    try:
        with open('data.txt', 'r', encoding='utf-8') as file:
            lines = file.readlines()
            for i in range(0, len(lines), 7):
                if lines[i].strip() == login:
                    return True
    except:
        pass
    return False

# функция для проверки существующей почты и телефона
def check_unique_data(email, phone):
    try:
        with open('data.txt', 'r', encoding='utf-8') as file:
            lines = file.readlines()
            for i in range(0, len(lines), 7):
                if i+2 < len(lines) and lines[i+2].strip() == email:
                    return "email"
                if i+3 < len(lines) and lines[i+3].strip() == phone:
                    return "phone"
    except:
        pass
    return None

# функция для авторизации
def login_user():
    print("\n=== АВТОРИЗАЦИЯ ===")
    login = input("Введите логин: ")
    password = input("Введите пароль: ")
    password_hash = hash_password(password)
    
    try:
        with open('data.txt', 'r', encoding='utf-8') as file:
            lines = file.readlines()
            for i in range(0, len(lines), 7):
                if i+1 < len(lines):
                    stored_login = lines[i].strip()
                    stored_hash = lines[i+1].strip()
                    if stored_login == login and stored_hash == password_hash:
                        print(f"\nАвторизация успешна! Добро пожаловать, {login}!")
                        return True
    except:
        pass
    
    print("Неверный логин или пароль!")
    return False

#начало
print('Введите логин:\n')
while login := input():
    if login.isalnum() and login.isascii() and len(login) >= 5:
        if check_login_exists(login):
            print('Пользователь с таким логином уже существует.')
            print('Введите другой логин:\n')
            continue
        print('Введите пароль:\n')
        break
    else:
        print('Логин состоит не менее чем из 5 символов из набора латинских букв и цифр.')
        print('Повторите ввод логина:\n')

def check_propis(s):
    lowerr = any(c.islower() for c in s)
    upperr = any(c.isupper() for c in s)
    dig = any(c.isdigit() for c in s)
    spec = any(not(c.isalnum()) for c in s)
    return lowerr and upperr and dig and spec

while password := input():
    if len(password) >= 8 and check_propis(password):
        print('Повторите пароль:\n')
        break
    else:
        print('''Пароль должен состоять не менее чем из 8 символов, содержать как минимум одну
              строчную и одну прописную букву, хотя бы одну цифру и хотя бы один специальный символ.''')
        print('Неверный ввод пароля:\n')

while password_2 := input():
    if password_2 == password:
        break
    else:
        print('Повтор пароля обязан совпадать c паролем')
        print('Пароли не совпадают, повторите:\n')

print('Введите адрес электронной почты:\n')
while True:
    mail = input()
    if mail.count('@') == 1 and mail[0] != '@' and mail[-1] != '@':
        break
    else:
        print('''Адрес электронной почты должен содержать ровно один символ @,
              но не начинаться с него и не заканчиваться им.''')
        print('Повторите ввод:\n')

print('Введите номер телефона:\n')
while True:
    phone_input = input()
    phone_clean = phone_input.replace(' ', '')
    
    if (phone_clean[:2] == '+7' and len(phone_clean) == 12 and phone_clean[2:].isdigit())\
    or (phone_clean[0] == '8' and len(phone_clean) == 11 and phone_clean[1:].isdigit()):
        if phone_clean[0] == '8':
            phone = '+7' + phone_clean[1:]
        else:
            phone = phone_clean
        
        check_result = check_unique_data(mail, phone)
        
        if check_result == "email":
            print('Пользователь с такой почтой уже существует.')
            print('Введите другой email:\n')
            while True:
                mail = input()
                if mail.count('@') == 1 and mail[0] != '@' and mail[-1] != '@':
                    break
                else:
                    print('Неправильный формат email, повторите ввод:\n')
            continue  
            
        elif check_result == "phone":
            print('Пользователь с таким номером телефона уже существует.')
            print('Введите другой номер телефона:\n')
            continue  
            
        break  # Все проверки пройдены
    else:
        print('''Телефон вводится в следующем формате: сначала идёт +7 или 8, а затем 10 цифр
              с любым количеством пробелов между ними и без каких-либо иных символов.''')
        print('Повторите ввод номера телефона:\n')

print('Введите ФИО (по желанию):\n')
fio = input()
if fio == '':
    fio = '-'

print('Введите город проживания:\n')
place = input()
if place == '':
    place = '-'

print('Расскажите о себе кратко:\n')
o_sebe = input()
if o_sebe == '':
    o_sebe = '-'

password_hash = hash_password(password)

with open('data.txt', 'a', encoding='utf-8') as file:
    file.write(f'{login}\n')
    file.write(f'{password_hash}\n')
    file.write(f'{mail}\n')
    file.write(f'{phone}\n')
    file.write(f'{fio}\n')
    file.write(f'{place}\n')
    file.write(f'{o_sebe}\n')

print('\n=== РЕГИСТРАЦИЯ УСПЕШНО ЗАВЕРШЕНА! ===')
print(f'Логин: {login}')
print(f'Email: {mail}')
print(f'Телефон: {phone}')

#Авторизация
auth = input('\nХотите выполнить авторизацию? (да/нет): ')
if auth.lower() == 'да':
    login_user()