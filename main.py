'''
- Створення класу Birthday з можливістю додавання поля для дня народження до контакту.
- Підтримкf нового списку команд, зокрема обробки додавання та показу дня народження для контактів.
- Коректне закриття програми після виконання команди close або exit.'''


from collections import UserDict
from datetime import datetime, timedelta


class Field:                    # Базовий клас для полів запису.
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):              # Клас для зберігання імені контакту. Обов'язкове поле.
    # реалізація класу
        pass
		
class Phone(Field):             # Клас для зберігання номера телефону. Має валідацію формату (10 цифр).
    def __init__(self, value):
        if len(value) != 10 or not value.isdigit():
            raise ValueError("Please insert 10 numbers")
        super().__init__(value) # З логіки прописаного батьківського Field - по суті ми маємо повернути туди поле

class Birthday(Field):
    def __init__(self, value):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y")
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")

class Record:                   # Клас для зберігання інформації про контакт, включно з іменем та списком телефонів.
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone_number):
        phone = Phone(phone_number)     # Створюю об'єкт Phone з phone_number
        self.phones.append(phone)       # Додаю його в список self.phones  
               
    def remove_phone(self, phone_number):
        for phone in self.phones:
            if phone.value == phone_number:  # Порівнюю значення (а не об'єкт)
                self.phones.remove(phone)
                break                            
    
    def edit_phone(self, old_number, new_number):
         for phone in self.phones:
            if phone.value == old_number:  
                phone.value = new_number
                break  

    def find_phone(self, phone_number):
        for phone in self.phones:
            if phone.value == phone_number:
                return phone  # Повертаємо об'єкт Phone
        return None
    
    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday) 

    def __str__(self):
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}"

class AddressBook(UserDict):                    # Клас для зберігання записів та керування ними
    def add_record(self, record):
        self.data[record.name.value] = record   # додає запис до self.data
    
    def find(self, name):                       # знаходить запис за ім'ям
        return self.data.get(name)
    
    def delete(self, name):                     # видаляє запис за ім'ям
        if name in self.data:
            del self.data[name]

    def get_upcoming_birthdays(self):          # адаптовано з четвертого домашнього завдання
        greet_list_of_dict = []                # у цьому списку словників будемо збирати тих, кого вітати
        today_date = datetime.today().date()

        for user in self.data.values():
            if user.birthday is None:
                continue
            birth_date = user.birthday.value.date()
            birthday_this_year = birth_date.replace(year=today_date.year) #замінюємо рік на поточний

            if birthday_this_year < today_date: #якщо дата пройшла - рік замінюємо на наступний
                birthday_this_year = birthday_this_year.replace(year=today_date.year + 1)
        
            delta_days = (birthday_this_year-today_date).days
            if 1 <= delta_days <= 7: #перевірка на входження у 7 днів
                if birthday_this_year.weekday() == 5:  #перевірка на вихідні (субота) + переносимо дату на понеділок
                    birthday_this_year += timedelta(days=2)
                elif birthday_this_year.weekday() == 6:  #перевірка на вихідні (неділя)
                    birthday_this_year += timedelta(days=1)
                greet_list_of_dict.append({ 
                "name": user.name.value, 
                "congratulation_date": birthday_this_year.strftime("%d-%m-%Y") 
                })
        return greet_list_of_dict

# Консольний застосунок CLI (Command Line Interface) складається з 3-x основних елементів:
# 1. Парсер команд. Частина, яка відповідає за розбір введених користувачем
# рядків, виділення з рядка ключових слів та модифікаторів команд.

def parse_input(user_input):         
    cmd, *args = user_input.split() 
    cmd = cmd.strip().lower()
    return cmd, *args

# Декоратори для обробки помилок. Повинні обробляти винятки, що виникають у функціях handler, і це винятки 
# KeyError, ValueError, IndexError

def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError:
            return "Give me name and(or) phone please."
        except KeyError:
            return "Contact not found."
        except IndexError:
            return "Not enough arguments."
    return inner

# 2. Функції обробники команд - набір функцій (handler), що відповідають за безпосереднє виконання команд.
# Додаємо новий контакт
@input_error
def add_contact(args, book: AddressBook):
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)
    return message

# Зберігаємо в пам'яті новий номер телефону phone для контакту username, що вже існує в записнику.
@input_error
def change_contact(args, book: AddressBook):
    name, old_number, new_number, *_ = args
    record = book.find(name)
    if record is None:
        return "No such name in AddressBook."
    else:
        record.edit_phone(old_number, new_number)
    return "Contact updated."

# Виводимо у консоль номер телефону для зазначеного контакту username.    
@input_error
def phone_username(args, book: AddressBook):
    name = args[0] 
    record = book.find(name)
    if record is None:
        return "No such name in AddressBook."
    else: 
        return str(record)
    
# Виводимо всі збереженні контакти з номерами телефонів у консоль.
def all(book: AddressBook):
    if not book:  # ← перевірка перед будь-якими діями
        return "No records found."
    result = []
    for record in book.values():
        result.append(str(record))
    return "\n".join(result)

# Додаємо до контакту день народження у форматі DD.MM.YYYY
@input_error
def add_birthday(args, book: AddressBook): 
    name, birthday, *_ = args 
    record = book.find(name)
    message = f"Birthday to {name} added."
    if record is None:
        message = "No such name in AddressBook."
    else:
        record.add_birthday(birthday)
    return message

# Показуємо день народження контакту
@input_error
def show_birthday(args, book: AddressBook): 
    name = args[0]
    record = book.find(name)
    if record is None:
        return "No such name in AddressBook."
    if record.birthday is None:        # якщо немає запису дня народження
        return "No birthday set."
    else:
        return f"{name}: {record.birthday.value.strftime('%d.%m.%Y')}"
    
# Повертає список користувачів, яких потрібно привітати по днях на наступному тижні
@input_error
def birthdays(args, book: AddressBook): 
    result = book.get_upcoming_birthdays()
    if not result:
        return "No upcoming birthdays."
    return "\n".join(f"{item['name']}: {item['congratulation_date']}" for item in result)

# 3. Цикл запит-відповідь. Ця частина застосунку відповідає за отримання від користувача даних 
# та повернення користувачеві відповіді від функції - handler-а.
def main():
    book = AddressBook()
    print("Welcome to the assistant bot!\nEnter a command (for username and phone):\n- add\n- change\n- phone\n- all\nor 'exit'/'close' for stop:")
    while True:
        user_input = input("-> ")
        command, *args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "phone":
            print(phone_username(args, book))

        elif command == "all":
            print(all(book))

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book)) 

        elif command == "birthdays":
            print(birthdays(args, book))  

        else:
            print("Invalid command.")

if __name__ == "__main__":
    main()