import string
import random



class CipherSuite:
    def __init__(self):
        self.alphabet = string.ascii_uppercase
        self.alphabet_lower = string.ascii_lowercase
    
    
    def caesar_encrypt(self, text, shift):
        result = ""
        for char in text:
            if char.isupper():
                result += chr((ord(char) + shift - 65) % 26 + 65)
            elif char.islower():
                result += chr((ord(char) + shift - 97) % 26 + 97)
            else:
                result += char
        return result
    
    def caesar_decrypt(self, text, shift):
        return self.caesar_encrypt(text, -shift)
    
    
    def generate_monoalphabetic_key(self):
        letters = list(self.alphabet)
        random.shuffle(letters)
        return dict(zip(self.alphabet, letters))
    
    def monoalphabetic_encrypt(self, text, key):
        result = ""
        for char in text.upper():
            if char in key:
                result += key[char]
            else:
                result += char
        return result
    
    def monoalphabetic_decrypt(self, text, key):
        reverse_key = {v: k for k, v in key.items()}
        result = ""
        for char in text.upper():
            if char in reverse_key:
                result += reverse_key[char]
            else:
                result += char
        return result
    
    
    def prepare_playfair_matrix(self, key):
        key = key.upper().replace('J', 'I')
        matrix = []
        used_chars = set()
        
        for char in key:
            if char not in used_chars and char.isalpha():
                matrix.append(char)
                used_chars.add(char)
        
        for char in self.alphabet:
            if char not in used_chars and char != 'J':
                matrix.append(char)
                used_chars.add(char)
        
        return [matrix[i:i+5] for i in range(0, 25, 5)]
    
    def prepare_playfair_text(self, text, encrypt=True):
        text = text.upper().replace('J', 'I')
        prepared = ""
        i = 0

        while i < len(text):
            if not text[i].isalpha():
                prepared += text[i]
                i += 1
                continue

            char1 = text[i]

            if i == len(text) - 1:
                prepared += char1 + 'X'
                break

            j = i + 1
            while j < len(text) and not text[j].isalpha():
                j += 1

            if j >= len(text):
                prepared += char1 + 'X'
                break

            char2 = text[j]

            if char1 == char2:
                prepared += char1 + 'X'
                i += 1
            else:
                prepared += char1 + char2
                i = j + 1

        return prepared
    
    def find_position(self, matrix, char):
        for i in range(5):
            for j in range(5):
                if matrix[i][j] == char:
                    return i, j
        return None
    
    def playfair_encrypt(self, text, key):
        matrix = self.prepare_playfair_matrix(key)
        prepared_text = self.prepare_playfair_text(text, encrypt=True)
        result = ""
        
        i = 0
        while i < len(prepared_text):
            if not prepared_text[i].isalpha():
                result += prepared_text[i]
                i += 1
                continue
            
            char1 = prepared_text[i]
            char2 = prepared_text[i + 1]
            
            row1, col1 = self.find_position(matrix, char1)
            row2, col2 = self.find_position(matrix, char2)
            
            if row1 == row2:
                result += matrix[row1][(col1 + 1) % 5]
                result += matrix[row2][(col2 + 1) % 5]
            elif col1 == col2:
                result += matrix[(row1 + 1) % 5][col1]
                result += matrix[(row2 + 1) % 5][col2]
            else:
                result += matrix[row1][col2]
                result += matrix[row2][col1]
            
            i += 2
        
        return result
    
    def playfair_decrypt(self, text, key):
        matrix = self.prepare_playfair_matrix(key)
        result = ""

        i = 0
        while i < len(text):
            if not text[i].isalpha():
                result += text[i]
                i += 1
                continue

            char1 = text[i]
            char2 = text[i + 1]

            row1, col1 = self.find_position(matrix, char1)
            row2, col2 = self.find_position(matrix, char2)

            if row1 == row2:
                result += matrix[row1][(col1 - 1) % 5]
                result += matrix[row2][(col2 - 1) % 5]
            elif col1 == col2:
                result += matrix[(row1 - 1) % 5][col1]
                result += matrix[(row2 - 1) % 5][col2]
            else:
                result += matrix[row1][col2]
                result += matrix[row2][col1]

            i += 2

        
        cleaned = []
        i = 0
        while i < len(result):
            if i <= len(result) - 3 and result[i] == result[i+2] and result[i+1] == 'X':
                cleaned.append(result[i])
                cleaned.append(result[i+2])
                i += 3
            else:
                cleaned.append(result[i])
                i += 1

       
        if cleaned and cleaned[-1] == 'X':
            cleaned.pop()

        decrypted = ''.join(cleaned)

        return decrypted
    
    
    def text_to_numbers(self, text):
        return [ord(char.upper()) - 65 for char in text if char.isalpha()]
    
    def numbers_to_text(self, numbers):
        return ''.join([chr(num + 65) for num in numbers])
    
    def matrix_multiply(self, matrix, vector):
        result = []
        for i in range(len(matrix)):
            total = 0
            for j in range(len(vector)):
                total += matrix[i][j] * vector[j]
            result.append(total % 26)
        return result
    
    def matrix_determinant_2x2(self, matrix):
        return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]
    
    def matrix_inverse_2x2(self, matrix):
        det = self.matrix_determinant_2x2(matrix) % 26
        
        det_inv = None
        for i in range(26):
            if (det * i) % 26 == 1:
                det_inv = i
                break
        
        if det_inv is None:
            raise ValueError("Matrix is not invertible")
        
        inv_matrix = [
            [matrix[1][1] * det_inv % 26, -matrix[0][1] * det_inv % 26],
            [-matrix[1][0] * det_inv % 26, matrix[0][0] * det_inv % 26]
        ]
        
        for i in range(2):
            for j in range(2):
                if inv_matrix[i][j] < 0:
                    inv_matrix[i][j] += 26
        
        return inv_matrix
    
    def hill_encrypt(self, text, key_matrix):
        text_numbers = self.text_to_numbers(text)

        original_length = len(text_numbers)

        if len(text_numbers) % len(key_matrix) != 0:
            padding = len(key_matrix) - (len(text_numbers) % len(key_matrix))
            text_numbers.extend([23] * padding)

        result_numbers = []

        for i in range(0, len(text_numbers), len(key_matrix)):
            block = text_numbers[i:i + len(key_matrix)]
            encrypted_block = self.matrix_multiply(key_matrix, block)
            result_numbers.extend(encrypted_block)

        return self.numbers_to_text(result_numbers), original_length
    
    def hill_decrypt(self, text, key_matrix, original_length):
        if len(key_matrix) == 2:
            inv_key = self.matrix_inverse_2x2(key_matrix)
        else:
            raise ValueError("Larger matrices require numpy")

        text_numbers = self.text_to_numbers(text)
        result_numbers = []

        for i in range(0, len(text_numbers), len(key_matrix)):
            block = text_numbers[i:i + len(key_matrix)]
            decrypted_block = self.matrix_multiply(inv_key, block)
            result_numbers.extend(decrypted_block)

        result_numbers = result_numbers[:original_length]

        return self.numbers_to_text(result_numbers)
    
    
    def polyalphabetic_encrypt(self, text, key):
        result = ""
        key = key.upper()
        key_index = 0
        
        for char in text:
            if char.isalpha():
                shift = ord(key[key_index % len(key)]) - 65
                if char.isupper():
                    result += chr((ord(char) + shift - 65) % 26 + 65)
                else:
                    result += chr((ord(char) + shift - 97) % 26 + 97)
                key_index += 1
            else:
                result += char
        
        return result
    
    def polyalphabetic_decrypt(self, text, key):
        result = ""
        key = key.upper()
        key_index = 0
        
        for char in text:
            if char.isalpha():
                shift = ord(key[key_index % len(key)]) - 65
                if char.isupper():
                    result += chr((ord(char) - shift - 65) % 26 + 65)
                else:
                    result += chr((ord(char) - shift - 97) % 26 + 97)
                key_index += 1
            else:
                result += char
        
        return result
    
   
    def generate_otp_key(self, length):
        return ''.join(random.choice(self.alphabet) for _ in range(length))
    
    def one_time_pad_encrypt(self, text, key):
        result = ""
        text = text.upper()
        
        for i, char in enumerate(text):
            if char.isalpha():
                text_num = ord(char) - 65
                key_num = ord(key[i % len(key)]) - 65
                encrypted_num = (text_num + key_num) % 26
                result += chr(encrypted_num + 65)
            else:
                result += char
        
        return result
    
    def one_time_pad_decrypt(self, text, key):
        result = ""
        text = text.upper()
        
        for i, char in enumerate(text):
            if char.isalpha():
                text_num = ord(char) - 65
                key_num = ord(key[i % len(key)]) - 65
                decrypted_num = (text_num - key_num) % 26
                result += chr(decrypted_num + 65)
            else:
                result += char
        
        return result


def demonstrate_ciphers():
    cipher = CipherSuite()
    
    print("=" * 60)
    print("CRYPTOGRAPHY CIPHER DEMONSTRATION (FIXED)")
    print("=" * 60)
    
    
    plaintext = "HELLO"
    print(f"Original Text: {plaintext}\n")
    
    
    print("1. CAESAR CIPHER")
    caesar_encrypted = cipher.caesar_encrypt(plaintext, 3)
    caesar_decrypted = cipher.caesar_decrypt(caesar_encrypted, 3)
    print(f"Encrypted: {caesar_encrypted}")
    print(f"Decrypted: {caesar_decrypted}\n")
    
    
    print("2. MONOALPHABETIC CIPHER")
    mono_key = cipher.generate_monoalphabetic_key()
    mono_encrypted = cipher.monoalphabetic_encrypt(plaintext, mono_key)
    mono_decrypted = cipher.monoalphabetic_decrypt(mono_encrypted, mono_key)
    print(f"Key Sample: {dict(list(mono_key.items())[:5])}...")  
    print(f"Encrypted: {mono_encrypted}")
    print(f"Decrypted: {mono_decrypted}\n")
    
    
    print("3. PLAYFAIR CIPHER")
    playfair_key = "KEYWORD"
    playfair_encrypted = cipher.playfair_encrypt(plaintext, playfair_key)
    playfair_decrypted = cipher.playfair_decrypt(playfair_encrypted, playfair_key)
    print(f"Key: {playfair_key}")
    print(f"Encrypted: {playfair_encrypted}")
    print(f"Decrypted: {playfair_decrypted}\n")
    
    print("4. HILL CIPHER")
    hill_key = [[2, 1], [3, 4]]
    hill_encrypted, original_length = cipher.hill_encrypt(plaintext, hill_key)
    hill_decrypted = cipher.hill_decrypt(hill_encrypted, hill_key, original_length)
    print(f"Key Matrix: {hill_key}")
    print(f"Encrypted: {hill_encrypted}")
    print(f"Decrypted: {hill_decrypted}\n")
    
    print("5. POLYALPHABETIC CIPHER (Vigenère)")
    poly_key = "KEY"
    poly_encrypted = cipher.polyalphabetic_encrypt(plaintext, poly_key)
    poly_decrypted = cipher.polyalphabetic_decrypt(poly_encrypted, poly_key)
    print(f"Key: {poly_key}")
    print(f"Encrypted: {poly_encrypted}")
    print(f"Decrypted: {poly_decrypted}\n")
    

    print("6. ONE-TIME PAD")
    otp_key = cipher.generate_otp_key(len(plaintext))
    otp_encrypted = cipher.one_time_pad_encrypt(plaintext, otp_key)
    otp_decrypted = cipher.one_time_pad_decrypt(otp_encrypted, otp_key)
    print(f"Key: {otp_key}")
    print(f"Encrypted: {otp_encrypted}")
    print(f"Decrypted: {otp_decrypted}\n")

if __name__ == "__main__":
    demonstrate_ciphers()