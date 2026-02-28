import collections
from datetime import datetime, timedelta


class AddressBookError(Exception):
    pass


class NameFormatError(AddressBookError):
    pass


class PhoneFormatError(AddressBookError):
    pass


class BirthdayFormatError(AddressBookError):
    pass


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    def __init__(self, value):
        if not value or len(value.strip()) < 2:
            raise NameFormatError("Name must be at least 2 characters long.")
        super().__init__(value.strip())


class Phone(Field):
    def __init__(self, value):
        if not (value.isdigit() and len(value) == 10):
            raise PhoneFormatError("Phone number must contain 10 digits.")
        super().__init__(value)


class Birthday(Field):
    def __init__(self, value):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise BirthdayFormatError("Invalid date format. Use DD.MM.YYYY")


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def add_birthday(self, birthday_str):
        self.birthday = Birthday(birthday_str)

    def edit_phone(self, old_phone, new_phone):
        for i, p in enumerate(self.phones):
            if p.value == old_phone:
                self.phones[i] = Phone(new_phone)
                return
        raise ValueError(f"Phone {old_phone} not found.")

    def find_phone(self, phone):
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def __str__(self):
        bd_str = (
            self.birthday.value.strftime("%d.%m.%Y") if self.birthday else "Not set"
        )
        ph_str = "; ".join(p.value for p in self.phones) if self.phones else "No phones"
        return f"Contact name: {self.name.value:10} | phones: {ph_str:25} | birthday: {bd_str}"


class AddressBook(collections.UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def get_upcoming_birthdays(self):
        today = datetime.today().date()
        upcoming = []
        for record in self.data.values():
            if not record.birthday:
                continue
            bday = record.birthday.value.replace(year=today.year)
            if bday < today:
                bday = bday.replace(year=today.year + 1)
            if 0 <= (bday - today).days <= 7:
                congrat_date = bday
                if congrat_date.weekday() == 5:
                    congrat_date += timedelta(days=2)
                elif congrat_date.weekday() == 6:
                    congrat_date += timedelta(days=1)
                upcoming.append(
                    {
                        "name": record.name.value,
                        "congratulation_date": congrat_date.strftime("%d.%m.%Y"),
                    }
                )
        return upcoming


def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except (
            ValueError,
            PhoneFormatError,
            BirthdayFormatError,
            NameFormatError,
        ) as e:
            return str(e)
        except KeyError:
            return "Contact not found."
        except IndexError:
            return "Missing arguments. Please provide all necessary data."

    return inner


def parse_input(user_input):
    if not user_input.strip():
        return "", []
    cmd, *args = user_input.split()
    return cmd.strip().lower(), *args


@input_error
def add_contact(args, book):
    name, phone, *_ = args
    record = book.find(name)
    if record is None:
        record = Record(name)
        book.add_record(record)
        msg = "Contact added."
    else:
        msg = "Phone added to existing contact."
    record.add_phone(phone)
    return msg


@input_error
def change_contact(args, book):
    name, old_phone, new_phone = args
    record = book.find(name)
    if record:
        record.edit_phone(old_phone, new_phone)
        return "Phone updated."
    return "Contact not found."


@input_error
def show_phone(args, book):
    record = book.find(args[0])
    return str(record) if record else "Contact not found."


@input_error
def add_birthday(args, book):
    name, bday = args
    record = book.find(name)
    if record:
        record.add_birthday(bday)
        return "Birthday added."
    return "Contact not found."


@input_error
def show_birthday(args, book):
    record = book.find(args[0])
    if record and record.birthday:
        return f"{record.name.value}'s birthday: {record.birthday.value.strftime('%d.%m.%Y')}"
    return "Birthday info not found."


@input_error
def birthdays(args, book):
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No birthdays in the next 7 days."
    return "\n".join([f"{u['name']}: {u['congratulation_date']}" for u in upcoming])


def main():
    book = AddressBook()
    print("Welcome to the assistant bot!")
    commands = {
        "hello": lambda a, b: "How can I help you?",
        "add": add_contact,
        "change": change_contact,
        "phone": show_phone,
        "all": lambda a, b: (
            "\n".join(str(r) for r in b.data.values()) if b.data else "Book is empty."
        ),
        "add-birthday": add_birthday,
        "show-birthday": show_birthday,
        "birthdays": birthdays,
    }
    while True:
        user_input = input("Enter a command: ")
        command, *args = parse_input(user_input)
        if command in ["close", "exit"]:
            print("Good bye!")
            break
        handler = commands.get(command)
        if handler:
            print(handler(args, book))
        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()
