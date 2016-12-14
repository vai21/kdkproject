import hashlib
import base64
import logging

from Crypto.Cipher import AES
from Crypto.Util import Counter
import shortuuid

from app.common import constants
from config import SECRET_KEY_VALUE


class PKCS7Encoder():
    """
    Technique for padding a string as defined in RFC 2315, section 10.3,
    note #2
    """
    class InvalidBlockSizeError(Exception):
        """Raised for invalid block sizes"""
        pass

    def __init__(self, block_size=16):
        if block_size < 2 or block_size > 255:
            raise PKCS7Encoder.InvalidBlockSizeError('The block size must be '
                                                     'between 2 and 255, inclusive')
        self.block_size = block_size

    def encode(self, text):
        text_length = len(text)
        amount_to_pad = self.block_size - (text_length % self.block_size)
        if amount_to_pad == 0:
            amount_to_pad = self.block_size
        pad = chr(amount_to_pad)
        return text + pad * amount_to_pad

    def decode(self, text):
        pad = ord(text[-1])
        return text[:-pad]


class CipherPy(object):
    iv = '1234567890123456'

    salt_cbc = '8D5A916101200220'
    key = '349046F45F2270AD1032F79626E03CEC'
    iv_cbc = '31014F8B2FA548767516B6D308D937DF'

    salt_ctr = 'BC2959268AB6F8E5'
    key_ctr = '4E41D86A14239772DBE21542FC9AD854'
    iv_ctr = '4B896962E9BE5396238F9B161279696A'

    pkcs = PKCS7Encoder(16)

    logger = logging.getLogger('core_view_logger')

    @staticmethod
    def md5sum(raw):
        m = hashlib.md5()
        m.update(raw)
        return m.hexdigest()

    BS = AES.block_size
    ctr = Counter.new(128, initial_value=long(iv.encode("hex"), 16))

    @staticmethod
    def pad(s):
        """note that the padding is no necessary"""
        return s + (CipherPy.BS - len(s) % CipherPy.BS) * chr(CipherPy.BS - len(s) % CipherPy.BS)

    @staticmethod
    def unpad(s):
        return s[0:-ord(s[-1])]

    def __init__(self):
        self.cnter_cb_called = 0
        self.secret = None

    def _reset_counter_callback_state(self, secret):
        self.cnter_cb_called = 0
        self.secret = secret

    def _counter_callback(self):
        """
        this function should be stateful
        """
        self.cnter_cb_called += 1
        return self.secret[self.cnter_cb_called % CipherPy.BS] * CipherPy.BS

    def encrypt(self, raw):
        try:
            cipher = AES.new(self.key, AES.MODE_CBC, self.iv)
            length = 16 - (len(raw) % 16)
            raw = chr(length)*length + chr(16)*16 + raw
            enc = cipher.encrypt(raw)
            result = base64.b64encode(enc)

            return result
        except Exception as e:
            self.logger.debug('Crypto enc : ' + str(e))
            return ''

    def decrypt(self, enc):
        try:
            enc = base64.b64decode(enc)
            cipher = AES.new(self.key, AES.MODE_CBC, self.iv)
            raw_padded = cipher.decrypt(enc)
            return raw_padded[16:].split('\x00')[0]
        except Exception as e:
            self.logger.debug('Crypto dec : ' + str(e))
            return ''

    def encrypt_internal(self, raw):
        try:
            cipher = AES.new(self.key, AES.MODE_CBC, self.iv)
            raw_padded = self.pkcs.encode(raw)
            enc = cipher.encrypt(raw_padded)
            result = base64.b64encode(enc)
            return result
        except Exception as e:
            self.logger.debug('Crypto enc : ' + str(e))
            return ''

    def decrypt_internal(self, enc):
        try:
            enc = base64.b64decode(enc)
            cipher = AES.new(self.key, AES.MODE_CBC, self.iv)
            raw_padded = cipher.decrypt(enc)
            return self.pkcs.decode(raw_padded)
        except Exception as e:
            self.logger.debug('Crypto dec : ' + str(e))
            return ''


class HashGenerator:
    def __init__(self):
        pass

    @staticmethod
    def generate_hash(algorithm, plain_text):
        if constants.CRYPTO_HASH_MD5 == algorithm:
            _hash = hashlib.md5()
            _hash.update(plain_text)
            return _hash.hexdigest()
        elif constants.CRYPTO_HASH_SHA1 == algorithm:
            _hash = hashlib.sha1()
            _hash.update(plain_text)
            return _hash.hexdigest()
        elif constants.CRYPTO_HASH_SHA224 == algorithm:
            _hash = hashlib.sha224()
            _hash.update(plain_text)
            return _hash.hexdigest()
        elif constants.CRYPTO_HASH_SHA256 == algorithm:
            _hash = hashlib.sha256()
            _hash.update(plain_text)
            return _hash.hexdigest()
        elif constants.CRYPTO_HASH_SHA384 == algorithm:
            _hash = hashlib.sha384()
            _hash.update(plain_text)
            return _hash.hexdigest()
        elif constants.CRYPTO_HASH_SHA512 == algorithm:
            _hash = hashlib.sha512()
            _hash.update(plain_text)
            return _hash.hexdigest()

    @staticmethod
    def short_token():
        """
        Generate a hash that can be used as an application identifier
        """
        _hash = hashlib.sha1(shortuuid.uuid())
        _hash.update(SECRET_KEY_VALUE)
        return _hash.hexdigest()[::2]

    @staticmethod
    def long_token():
        """
        Generate a hash that can be used as an application secret
        """
        _hash = hashlib.sha1(shortuuid.uuid())
        _hash.update(SECRET_KEY_VALUE)
        return _hash.hexdigest()


class Base64Util:
    def __init__(self):
        pass

    @staticmethod
    def encode(text):
        return base64.b64encode(str(text))

    @staticmethod
    def decode(text):
        return base64.b64decode(str(text))
