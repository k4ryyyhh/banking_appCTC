import sqlite3
import uuid
import os
import random

script_dir = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(script_dir, 'my_database.db')

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS accounts (
        id INTEGER PRIMARY KEY,
        account_id TEXT UNIQUE,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT,
        balance REAL
    )
''')
conn.commit()
try:
    cursor.execute("ALTER TABLE accounts ADD COLUMN password TEXT")
    conn.commit()
except sqlite3.OperationalError:
    pass  
try:
    cursor.execute("ALTER TABLE accounts ADD COLUMN account_id TEXT")
    conn.commit()
except sqlite3.OperationalError:
    pass  

def parse_amount(amount_str): # type: ignore
    """Parse a monetary amount string, handling commas and other common formats."""
    try:

        cleaned = amount_str.replace(',', '').replace(' ', '').strip() # type: ignore
        return float(cleaned) # type: ignore
    except ValueError:
        return None

EXCHANGE_RATES = { #type: ignore
    'Afghanistan': {'currency': 'AFN', 'rate': 70.00}, 'Albania': {'currency': 'ALL', 'rate': 100.00},
    'Algeria': {'currency': 'DZD', 'rate': 130.00}, 'Andorra': {'currency': 'EUR', 'rate': 1.00},
    'Angola': {'currency': 'AOA', 'rate': 650.00}, 'Antigua & Deps': {'currency': 'XCD', 'rate': 2.70},
    'Argentina': {'currency': 'ARS', 'rate': 950.00}, 'Armenia': {'currency': 'AMD', 'rate': 450.00},
    'Australia': {'currency': 'AUD', 'rate': 1.35}, 'Austria': {'currency': 'EUR', 'rate': 1.00},
    'Azerbaijan': {'currency': 'AZN', 'rate': 1.70},
    'Bahamas': {'currency': 'BSD', 'rate': 1.00}, 'Bahrain': {'currency': 'BHD', 'rate': 0.38},
    'Bangladesh': {'currency': 'BDT', 'rate': 85.00}, 'Barbados': {'currency': 'BBD', 'rate': 2.00},
    'Belarus': {'currency': 'BYN', 'rate': 3.00}, 'Belgium': {'currency': 'EUR', 'rate': 1.00},
    'Belize': {'currency': 'BZD', 'rate': 2.00}, 'Benin': {'currency': 'XOF', 'rate': 650.00},
    'Bhutan': {'currency': 'BTN', 'rate': 85.00}, 'Bolivia': {'currency': 'BOB', 'rate': 6.90},
    'Bosnia Herzegovina': {'currency': ' BAM', 'rate': 1.95}, 'Botswana': {'currency': 'BWP', 'rate': 12.50},
    'Brazil': {'currency': 'BRL', 'rate': 5.50}, 'Brunei': {'currency': 'BND', 'rate': 1.35},
    'Bulgaria': {'currency': 'BGN', 'rate': 1.95}, 'Burkina Faso': {'currency': 'XOF', 'rate': 650.00},
    'Burundi': {'currency': 'BIF', 'rate': 1800.00},
    'Cambodia': {'currency': 'KHR', 'rate': 4100.00}, 'Cameroon': {'currency': 'XAF', 'rate': 580.00},
    'Canada': {'currency': 'CAD', 'rate': 1.35}, 'Cape Verde': {'currency': 'CVE', 'rate': 95.00},
    'Central African Republic': {'currency': 'XAF', 'rate': 580.00}, 'Chad': {'currency': 'XAF', 'rate': 580.00},
    'Chile': {'currency': 'CLP', 'rate': 950.00}, 'China': {'currency': 'CNY', 'rate': 7.25},
    'Colombia': {'currency': 'COP', 'rate': 4100.00}, 'Comoros': {'currency': 'KMF', 'rate': 1150.00},
    'Congo': {'currency': 'CDF', 'rate': 2256.74}, 'Congo {Democratic Rep}': {'currency': 'CDF', 'rate': 2256.74},
    'Costa Rica': {'currency': 'CRC', 'rate': 633.33}, 'Croatia': {'currency': 'HRK', 'rate': 74.99},
    'Cuba': {'currency': 'CUP', 'rate': 25.00}, 'Canada': {'currency': 'CAD', 'rate': 1.35},
    'Croatia': {'currency': 'HRK', 'rate': 74.99}, 'Cyprus': {'currency': 'EUR', 'rate': 1.00},
    'Czech Republic': {'currency': 'CZK', 'rate': 25.00}, 'Denmark': {'currency': 'DKK', 'rate': 7.50},
    'Djibouti': {'currency': 'DJF', 'rate': 175.00}, 'Dominica': {'currency': 'XCD', 'rate': 2.70},
    'Dominican Republic': {'currency': 'DOP', 'rate': 56.00},
    'East Timor': {'currency': 'USD', 'rate': 1.00}, 'Ecuador': {'currency': 'USD', 'rate': 1.00},
    'Egypt': {'currency': 'EGP', 'rate': 30.90}, 'El Salvador': {'currency': 'USD', 'rate': 1.00},
    'Equatorial Guinea': {'currency': 'XAF', 'rate': 580.00}, 'Eritrea': {'currency': 'ERN', 'rate': 15.00},
    'Estonia': {'currency': 'EUR', 'rate': 1.00}, 'Ethiopia': {'currency': 'ETB', 'rate': 45.00},
    'Fiji': {'currency': 'FJD', 'rate': 2.00}, 'Finland': {'currency': 'EUR', 'rate': 1.00},
    'France': {'currency': 'EUR', 'rate': 1.00},
    'Gabon': {'currency': 'XAF', 'rate': 580.00}, 'Gambia': {'currency': 'GMD', 'rate': 55.00},
    'Georgia': {'currency': 'GEL', 'rate': 3.00}, 'Germany': {'currency': 'EUR', 'rate': 1.00},
    'Ghana': {'currency': 'GHS', 'rate': 6.50},'Greece': {'currency': 'EUR', 'rate': 1.00},
    'Grenada': {'currency': 'XCD', 'rate': 2.70}, 'Guatemala': {'currency': 'GTQ', 'rate': 7.80},
    'Guinea': {'currency': 'GNF', 'rate': 1000.00}, 'Guinea-Bissau': {'currency': 'XOF', 'rate': 650.00},
    'Guyana': {'currency': 'GYD', 'rate': 200.00},
    'Haiti': {'currency': 'HTG', 'rate': 110.00}, 'Honduras': {'currency': 'HNL', 'rate': 24.50},
    'Hungary': {'currency': 'HUF', 'rate': 330.00},
    'Iceland': {'currency': 'ISK', 'rate': 130.00}, 'India': {'currency': 'INR', 'rate': 83.50},
    'Indonesia': {'currency': 'IDR', 'rate': 15000.00}, 'Iran': {'currency': 'IRR', 'rate': 42000.00},
    'Iraq': {'currency': 'IQD', 'rate': 1450.00}, 'Ireland': {'currency': 'EUR', 'rate': 1.00},
    'Israel': {'currency': 'ILS', 'rate': 3.50}, 'Italy': {'currency': 'EUR', 'rate': 1.00},
    'Ivory Coast': {'currency': 'XOF', 'rate': 650.00},
    'Jamaica': {'currency': 'JMD', 'rate': 150.00}, 'Japan': {'currency': 'JPY', 'rate': 130.00},
    'Jordan': {'currency': 'JOD', 'rate': 1.41},
    'Kazakhstan': {'currency': 'KZT', 'rate': 425.00}, 'Kenya': {'currency': 'KES', 'rate': 130.00},
    'Kiribati': {'currency': 'AUD', 'rate': 1.50}, 'Korea North': {'currency': 'KPW', 'rate': 900.00},
    'Korea South': {'currency': 'KRW', 'rate': 1300.00}, 'Kosovo': {'currency': 'EUR', 'rate': 1.00},
    'Kuwait': {'currency': 'KWD', 'rate': 0.30}, 'Kyrgyzstan': {'currency': 'KGS', 'rate': 85.00},
    'Laos': {'currency': 'LAK', 'rate': 12000.00}, 'Latvia': {'currency': 'EUR', 'rate': 1.00},
    'Lebanon': {'currency': 'LBP', 'rate': 1500.00}, 'Lesotho': {'currency': 'LSL', 'rate': 15.00},
    'Liberia': {'currency': 'LRD', 'rate': 150.00}, 'Libya': {'currency': 'LYD', 'rate': 1.39},
    'Liechtenstein': {'currency': 'CHF', 'rate': 1.00}, 'Lithuania': {'currency': 'EUR', 'rate': 1.00},
    'Luxembourg': {'currency': 'EUR', 'rate': 1.00},
    'Macedonia': {'currency': 'MKD', 'rate': 56.00}, 'Madagascar': {'currency': 'MGA', 'rate': 4000.00},
    'Malawi': {'currency': 'MWK', 'rate': 1200.00}, 'Malaysia': {'currency': 'MYR', 'rate': 4.50},
    'Maldives': {'currency': 'MVR', 'rate': 15.00}, 'Mali': {'currency': 'XOF', 'rate': 650.00},
    'Malta': {'currency': 'EUR', 'rate': 1.00}, 'Marshall Islands': {'currency': 'USD', 'rate': 1.00},
    'Mauritania': {'currency': 'MRO', 'rate': 340.00}, 'Mauritius': {'currency': 'MUR', 'rate': 40.00},
    'Mexico': {'currency': 'MXN', 'rate': 20.00}, 'Micronesia': {'currency': 'USD', 'rate': 1.00},
    'Moldova': {'currency': 'MDL', 'rate': 18.00}, 'Monaco': {'currency': 'EUR', 'rate': 1.00},
    'Mongolia': {'currency': 'MNT', 'rate': 3500.00}, 'Montenegro': {'currency': 'EUR', 'rate': 1.00},
    'Morocco': {'currency': 'MAD', 'rate': 10.00}, 'Mozambique': {'currency': 'MZN', 'rate': 64.00},
    'Myanmar': {'currency': 'MMK', 'rate': 1700.00}, 'Namibia': {'currency': 'NAD', 'rate': 15.00},
    'Nauru': {'currency': 'AUD', 'rate': 1.50}, 'Nepal': {'currency': 'NPR', 'rate': 130.00},
    'Netherlands': {'currency': 'EUR', 'rate': 1.00}, 'New Zealand': {'currency': 'NZD', 'rate': 1.60},
    'Nicaragua': {'currency': 'NIO', 'rate': 36.00}, 'Niger': {'currency': 'XOF', 'rate': 650.00},
    'Nigeria': {'currency': 'NGN', 'rate': 1500.00}, 'Norway': {'currency': 'NOK', 'rate': 11.00},
    'Oman': {'currency': 'OMR', 'rate': 0.38}, 'Pakistan': {'currency': 'PKR', 'rate': 200.00}, # type: ignore
    'Palau': {'currency': 'USD', 'rate': 1.00}, 'Panama': {'currency': 'PAB', 'rate': 1.00},
    'Papua New Guinea': {'currency': 'PGK', 'rate': 3.50}, 'Paraguay': {'currency': 'PYG', 'rate': 7000.00},
    'Peru': {'currency': 'PEN', 'rate': 3.50}, 'Philippines': {'currency': 'PHP', 'rate': 57.00},
    'Poland': {'currency': 'PLN', 'rate': 4.50}, 'Portugal': {'currency': 'EUR', 'rate': 1.00},
    'Qatar': {'currency': 'QAR', 'rate': 3.64},
    'Romania': {'currency': 'RON', 'rate': 4.50}, 'Russia': {'currency': 'RUB', 'rate': 90.00},
    'Rwanda': {'currency': 'RWF', 'rate': 1000.00}, 'St Kitts & Nevis': {'currency': 'XCD', 'rate': 2.70},
    'St Lucia': {'currency': 'XCD', 'rate': 2.70}, 'Saint Vincent & the Grenadines': {'currency': 'XCD', 'rate': 2.70},
    'Samoa': {'currency': 'WST', 'rate': 2.60}, 'San Marino': {'currency': 'EUR', 'rate': 1.00},
    'Sao Tome & Principe': {'currency': 'STD', 'rate': 21500.00},
    'Saudi Arabia': {'currency': 'SAR', 'rate': 3.75}, 'Senegal': {'currency': 'XOF', 'rate': 650.00},
    'Serbia': {'currency': 'RSD', 'rate': 120.00}, 'Seychelles': {'currency': 'SCR', 'rate': 130.00},
    'Sierra Leone': {'currency': 'SLL', 'rate': 12000.00}, 'Singapore': {'currency': 'SGD', 'rate': 1.40},
    'Slovakia': {'currency': 'EUR', 'rate': 1.00}, 'Slovenia': {'currency': 'EUR', 'rate': 1.00},
    'Solomon Islands': {'currency': 'SBD', 'rate': 8.50}, 'Somalia': {'currency': 'SOS', 'rate': 170.00},
    'South Africa': {'currency': 'ZAR', 'rate': 17.50}, 'South Sudan': {'currency': 'SSP', 'rate': 360.00},
    'Spain': {'currency': 'EUR', 'rate': 1.00}, 'Sri Lanka': {'currency': 'LKR', 'rate': 190.00},
    'Sudan': {'currency': 'SDG', 'rate': 150.00}, 'Suriname': {'currency': 'SRD', 'rate': 3.50},
    'Swaziland': {'currency': 'SZL', 'rate': 15.00}, 'Sweden': {'currency': 'SEK', 'rate': 11.00},
    'Switzerland': {'currency': 'CHF', 'rate': 1.00}, 'Syria': {'currency': 'SYP', 'rate': 680.00},
    'Taiwan': {'currency': 'TWD', 'rate': 32.00}, 'Tajikistan': {'currency': 'TJS', 'rate': 11.00},
    'Tanzania': {'currency': 'TZS', 'rate': 2300.00}, 'Thailand': {'currency': 'THB', 'rate': 35.00},
    'Togo': {'currency': 'XOF', 'rate': 650.00}, 'Tonga': {'currency': 'TOP', 'rate': 2.50},
    'Trinidad & Tobago': {'currency': 'TTD', 'rate': 6.75}, 'Tunisia': {'currency': 'TND', 'rate': 3.30},
    'Turkey': {'currency': 'TRY', 'rate': 18.00}, 'Turkmenistan': {'currency': 'TMT', 'rate': 3.50},
    'Tuvalu': {'currency': 'AUD', 'rate': 1.50},
    'Uganda': {'currency': 'UGX', 'rate': 3600.00}, 'Ukraine': {'currency': 'UAH', 'rate': 30.00},
    'United Arab Emirates': {'currency': 'AED', 'rate': 3.67}, 'United Kingdom': {'currency': 'GBP', 'rate': 0.80},
    'Uruguay': {'currency': 'UYU', 'rate': 40.00}, 'Uzbekistan': {'currency': 'UZS', 'rate': 1000.00},
    'Vanuatu': {'currency': 'VUV', 'rate': 110.00}, 'Vatican City': {'currency': 'EUR', 'rate': 1.00},
    'Venezuela': {'currency': 'VES', 'rate': 36.00}, 'Vietnam': {'currency': 'VND', 'rate': 23500.00},
    'Yemen': {'currency': 'YER', 'rate': 250.00},
    'Zambia': {'currency': 'ZMW', 'rate': 20.00}, 'Zimbabwe': {'currency': 'ZWL', 'rate': 322.00}
}

def convert_currency(amount_usd, target_country): #type: ignore
    """Convert USD amount to target country's currency."""
    if target_country in EXCHANGE_RATES:
        rate = EXCHANGE_RATES[target_country]['rate'] #type: ignore
        currency_code = EXCHANGE_RATES[target_country]['currency'] #type: ignore
        converted_amount = amount_usd * rate #type: ignore
        return converted_amount, currency_code, rate #type: ignore
    else:
        return None, None, None

def main_menu():
    while True:
        print("\n Welcome to KamiBank App. How can we assist you today?")
        print("1. Create Account")
        print("2. Sign in")
        
        choice = input("Select an option between 1 and 2: ")
        
        if choice == '1':
            create_account()
        elif choice == '2':
            sign_in()
        else:
            print("Invalid choice. Please try again.")

def create_account():
    print("Perfect, please provide us with the following information:")
    name = input("Full name: ")
    email = input("Email: ")
    
    temp_password = ''.join([str(random.randint(0, 9)) for _ in range(8)])  # 8-digit numeric password
    
    account_id = str(uuid.uuid4())[:10].upper()  # 10-character unique account ID
    
    try:
        cursor.execute("INSERT INTO accounts (account_id, name, email, password, balance) VALUES (?, ?, ?, ?, ?)", 
                      (account_id, name, email, temp_password, 0.0))
        conn.commit()
        print(f"Account created successfully for {name}!")
        print(f"Your account ID is: {account_id}")
        print(f"Your temporary password is: {temp_password}")
        print("Please save these details - you will need them to sign in.")
    except sqlite3.IntegrityError:
        print("Email already exists. Please try again.")

def sign_in():
    print("Please sign in")
    email = input("Email: ")
    password = input("Password: ")
    
    cursor.execute("SELECT * FROM accounts WHERE email = ? AND password = ?", (email, password))
    account = cursor.fetchone()
    
    if account:
        db_id, account_id, name, stored_email, stored_password, balance = account  # type: ignore
        print(f"Hello, welcome back, {name}!")
        print(f"Account ID: {account_id}")
        banking_menu(name, balance)
    else:
        print("Invalid email or password. Please try again.")

def banking_menu(name, balance): #type: ignore
    while True:
        print(f"\nWelcome to KamiBank App, {name}. How can we assist you today?")
        print("1. Check balance.")
        print("2. Make a deposit")
        print("3. Make an international transaction.")
        print("4. Withdraw money.")
        print("5. Move money from checking account to savings account")
        print("6. Sign out")
        
        choice = input("Please choose between 1-6: ")
        
        if choice == '1':
            print(f"Current Balance: ${balance:.2f}")
        elif choice == '2':
            amount_str = input("How much money would you like to deposit? Amount: $")
            amount = parse_amount(amount_str)
            if amount is None:
                print("Invalid amount format. Please enter a valid number (e.g., 1000 or 1,000).")
            elif amount > 0:
                balance += amount #type: ignore
                print(f"Deposit successful! New balance: ${balance:.2f}")
            else:
                print("Please enter a positive amount.")
        elif choice == '3':
            print("\n--- International Transaction ---")
            print("Enter the country name (or part of it) you want to send money to.")
            print("Examples: USA, United States, UK, United Kingdom, Germany, France, etc.")
            
            country_input = input("Country: ").strip()
            target_country = None
            possible_matches = []
            
            if country_input in EXCHANGE_RATES:
                target_country = country_input
            else:
                for country in EXCHANGE_RATES:
                    if country_input.lower() in country.lower():
                        possible_matches.append(country) #type: ignore
                
                if len(possible_matches) == 1: #type: ignore
                    target_country = possible_matches[0] #type: ignore
                elif len(possible_matches) > 1: #type: ignore
                    print(f"\nMultiple countries found matching '{country_input}':")
                    for i, country in enumerate(possible_matches, 1): #type: ignore
                        print(f"  {i}. {country}")
                    match_choice = input("Enter the number of your choice: ")
                    if match_choice.isdigit() and 1 <= int(match_choice) <= len(possible_matches): #type: ignore
                        target_country = possible_matches[int(match_choice) - 1] #type: ignore
                    else:
                        print("Invalid selection.")
                        continue
                else:
                    print(f"No country found matching '{country_input}'. Please try again.")
                    continue
            
            if target_country is None:
                print("Could not determine the country. Please try again.")
                continue
            
            print(f"\nSelected: {target_country}")
            
            recipient_name = input("Enter the recipient's name: ").strip()
            if not recipient_name:
                print("Recipient name cannot be empty.")
                continue
            
            amount_str = input("Amount in USD: $")
            amount_usd = parse_amount(amount_str)
            
            if amount_usd is None:
                print("Invalid amount format. Please enter a valid number.")
                continue
            elif amount_usd <= 0:
                print("Please enter a positive amount.")
                continue
            elif amount_usd > balance:
                print("Insufficient funds for this transaction.")
                continue
            
            converted_amount, currency_code, rate = convert_currency(amount_usd, target_country) #type: ignore
            
            if converted_amount is not None:
                print(f"\n--- Transaction Summary ---")
                print(f"Recipient: {recipient_name}")
                print(f"Country: {target_country}")
                print(f"Amount: ${amount_usd:.2f} USD")
                print(f"Converted: {converted_amount:.2f} {currency_code}")
                print(f"Exchange rate: 1 USD = {rate:.2f} {currency_code}")
                print(f"\nSending {converted_amount:.2f} {currency_code} to {recipient_name} in {target_country}.")
                
                balance -= amount_usd #type: ignore
                print(f"Transaction completed. New balance: ${balance:.2f}")
            else:
                print("Error: Could not convert currency for this country.")
        elif choice == '4':
            amount_str = input("How much money would you like to withdraw? Amount: $")
            amount = parse_amount(amount_str)
            if amount is None:
                print("Invalid amount format. Please enter a valid number (e.g., 1000 or 1,000).")
            elif amount > 0 and amount <= balance:
                balance -= amount # type: ignore
                print(f"Withdrawal successful! New balance: ${balance:.2f}")
            elif amount > balance:
                print("Insufficient funds.")
            else:
                print("Please enter a positive amount.")
        elif choice == '5':
            print("To which account would you like to move your money?")
            account_type = input("Choose between 'Checking' or 'Savings': ")
            if account_type.lower() in ['checking', 'savings']:
                amount = float(input("how much money would you like to transfer? Amount: $"))
                if amount > 0 and amount <= balance:
                    balance -= amount # type: ignore
                    print(f"Transfer successful! New balance: ${balance:.2f}")
                else:
                    print("Invalid amount or insufficient funds. Please try again.")
        elif choice == '6':
            print("Signing out...")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main_menu()
