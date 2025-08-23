import math
import re
import pymem


class Pointers:
    def __init__(self, pid):
        self.pm = pymem.Pymem()
        self.pm.open_process_from_id(pid)
        self.CLIENT = 0x00400000
        
        self.CHAR_NAME_POINTER = 0x011450EC
        self.QUEUE_POINTER = 0x011BDF1C
        self.LOGIN_ERROR_POINTER = 0x012CE35C

        self.X_POINTER = self.get_pointer(self.CLIENT + 0x00D450EC, offsets=[0x810])
        self.Y_POINTER = self.get_pointer(self.CLIENT + 0x00D450EC, offsets=[0x814])
    
    def get_pointer(self, base_address, offsets):
        """
        Calcula o ponteiro final seguindo uma cadeia de offsets.
        """
        try:
            address = base_address
            for offset in offsets:  # Navega pelos offsets até o endereço final
                address = self.pm.read_int(address) + offset
            return address
        except Exception as e:
            #print(f"Erro ao calcular o ponteiro: {e}")
            return None
    
    def read_value(self, address, data_type="byte"):
        try:
            if data_type == "byte":
                return self.pm.read_bytes(address, 1)[0]  # Lê 1 byte
            elif data_type == "int":
                return self.pm.read_int(address)  # Lê 4 bytes como inteiro
            elif data_type == "float":
                return self.pm.read_float(address)  # Lê 4 bytes como float
            else:
                print(f"Tipo de dado desconhecido: {data_type}")
                return None
        except Exception as e:
            #print(f"Erro ao ler valor ({data_type}): {e}")
            return None

    def read_string_from_pointer(self, base_pointer, offset=0, max_length=50, encoding='utf-8'):
        """
        Lê uma string seguindo um ponteiro com melhor tratamento de erros e encodings
        """
        try:
            # Lê o ponteiro
            pointer_address = self.pm.read_int(base_pointer)
            if pointer_address == 0 or pointer_address < 0x1000:  # Verifica se é um ponteiro válido
                return ""

            final_address = pointer_address + offset

            # Lê os bytes
            byte_data = self.pm.read_bytes(final_address, max_length)
            if not byte_data:
                return ""

            # Procura pelo terminador nulo
            null_pos = byte_data.find(b'\x00')
            if null_pos != -1:
                byte_data = byte_data[:null_pos]

            # Tenta diferentes encodings
            for enc in [encoding, 'utf-8', 'latin-1', 'cp1252']:
                try:
                    string_data = byte_data.decode(enc)
                    # Filtra caracteres de controle
                    string_data = ''.join(char for char in string_data if char.isprintable() or char.isspace())
                    if string_data.strip():  # Se a string não está vazia após limpeza
                        return string_data.strip()
                except UnicodeDecodeError:
                    continue

            return ""
        except Exception as e:
            print(f"Erro ao ler string do ponteiro {hex(base_pointer)}: {e}")
            return ""

    def read_string_direct(self, address, max_length=50, encoding='utf-8'):
        """
        Lê uma string diretamente de um endereço com melhor tratamento
        """
        try:
            if address == 0 or address < 0x1000:
                return ""

            byte_data = self.pm.read_bytes(address, max_length)
            if not byte_data:
                return ""

            # Procura pelo terminador nulo
            null_pos = byte_data.find(b'\x00')
            if null_pos != -1:
                byte_data = byte_data[:null_pos]

            # Tenta diferentes encodings
            for enc in [encoding, 'utf-8', 'latin-1', 'cp1252']:
                try:
                    string_data = byte_data.decode(enc)
                    # Filtra caracteres de controle e inválidos
                    string_data = ''.join(char for char in string_data if char.isprintable() or char.isspace())
                    if string_data.strip():
                        return string_data.strip()
                except UnicodeDecodeError:
                    continue

            return ""
        except Exception as e:
            print(f"Erro ao ler string direta do endereço {hex(address)}: {e}")
            return ""

    def is_valid_string(self, text, min_length=1, max_length=50, allow_spaces=True):
        """
        Valida se uma string é válida baseada em critérios específicos
        """
        if not text or len(text) < min_length or len(text) > max_length:
            return False

        # Pattern mais flexível para nomes de jogadores/NPCs
        if allow_spaces:
            # Permite letras, números, espaços e alguns caracteres especiais comuns
            pattern = r"^[a-zA-Z0-9\s'._-]+$"
        else:
            # Apenas alfanumérico
            pattern = r"^[a-zA-Z0-9]+$"

        return re.match(pattern, text) is not None

    def get_char_name(self):
        """
        Obtém o nome do personagem com múltiplas tentativas
        """
        attempts = [
            # Tentativa 1: Método original
            lambda: self.read_string_from_pointer(self.CHAR_NAME_POINTER, offset=0xBC),

            # Tentativa 2: Método alternativo
            lambda: self.read_string_from_pointer(
                self.get_pointer(self.CLIENT + 0x00D450EC, offsets=[0xBC]) or 0
            ),

            # Tentativa 3: Leitura direta se o ponteiro for válido
            lambda: self.read_string_direct(self.CHAR_NAME_POINTER + 0xBC) if self.CHAR_NAME_POINTER else ""
        ]

        for attempt in attempts:
            try:
                name = attempt()
                if name and self.is_valid_string(name, min_length=2, max_length=20, allow_spaces=False):
                    return name
            except Exception as e:
                print(f"Erro na tentativa de leitura do nome: {e}")
                continue

        return "Unknown"
    
    def get_queue(self):
        # OPÇÃO 1: Se QUEUE_POINTER aponta para uma string diretamente
        q = self.read_string_direct(self.QUEUE_POINTER, max_length=50)
        return q
        
        # OPÇÃO 2: Se QUEUE_POINTER é um ponteiro para uma string
        # q = self.read_string_from_pointer(self.QUEUE_POINTER, offset=0, max_length=50)
        # return q
        
        # OPÇÃO 3: Se você quer converter o valor int para string
        # q = self.read_value(self.QUEUE_POINTER, data_type="int")
        # return str(q) if q is not None else ""

    def check_login(self):
        error = self.read_value(self.LOGIN_ERROR_POINTER, data_type="int")
        # print(f"Error: {error}")
        return error

    def get_x(self):
        x = self.read_value(self.X_POINTER, data_type="float") / 20
        return x > 0 and math.floor(x) or math.ceil(x)

    def get_y(self):
        y = self.read_value(self.Y_POINTER, data_type="float") / 20
        return y > 0 and math.floor(y) or math.ceil(y)

