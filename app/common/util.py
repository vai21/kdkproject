from datetime import datetime
import string
import random
import urllib
import re
import logging

from app import db
from app.common import constants
from app.common.crypto import HashGenerator


logger = logging.getLogger(__name__)


class PixUtil(object):
    @staticmethod
    def code_generator(size=8, chars=string.ascii_uppercase + string.digits):
        return ''.join(random.choice(chars) for _ in range(size))

    @staticmethod
    def string_to_date(day="1", month="1", year="1"):
        month = int(month) + 1
        if month < 10:
            month2 = '0' + str(month)
        else:
            month2 = str(month)

        if int(day) < 10:
            day2 = '0' + str(day)
        else:
            day2 = str(day)

        date_str = '' + str(year) + month2 + day2
        formatter_string = "%Y%m%d"
        datetime_object = datetime.strptime(date_str, formatter_string)
        return datetime_object.date()

    @staticmethod
    def compare_two_list(list1, list2):
        counter = len(list1)

        for obj_list2 in list2:
            for obj_list1 in list1:
                if obj_list2 == obj_list1:
                    counter -= 1
                    break

        if counter == 0:
            return True
        else:
            return False

    @staticmethod
    def url_with_querystring(path, **kwargs):
        return path + '?' + urllib.urlencode(kwargs)

    @staticmethod
    def is_blank_string(text):
        if text:
            if not text.strip():
                return True
            else:
                return False
        return True

    @staticmethod
    def atoi(text):
        return int(text) if text.isdigit() else text

    @staticmethod
    def natural_keys(text):
        """
        alist.sort(key=natural_keys) sorts in human order
        http://nedbatchelder.com/blog/200712/human_sorting.html
        (See Toothy's implementation in the comments)
        """
        return [PixUtil.atoi(c) for c in re.split('(\d+)', text)]

    @staticmethod
    def sort_digit_on_string(text):
        return text.sort(key=PixUtil.natural_keys)

    @staticmethod
    def list_to_string(my_list, delimeter):
        return delimeter.join(str(x) for x in my_list)

    @staticmethod
    def generate_paging_dict(page, total_pages):
        # if (Z < 1 || Z > max_page) { error;}
        r = (int(page)-1)/10
        start_page = 10*r + 1
        end_page = min(10*(r+1), total_pages)
        next_page = (end_page+1) if total_pages > end_page else total_pages
        return dict(start=start_page, end=end_page, active=page, next=next_page, total_page=total_pages)

    @staticmethod
    def generate_hash_sha512(text):
        return HashGenerator.generate_hash(constants.CRYPTO_HASH_SHA512, text)

    @staticmethod
    def generate_hash_sha256(text):
        return HashGenerator.generate_hash(constants.CRYPTO_HASH_SHA256, text)

    @staticmethod
    def get_class(kls):
        parts = kls.split('.')
        module = ".".join(parts[:-1])
        m = __import__(module)
        for comp in parts[1:]:
            m = getattr(m, comp)
        return m

    @staticmethod
    def generate_log(username, description, target=""):
        from app.accounts.models import LogAdmin
        try:
            desc = "{} {}".format(target, description)
            log = LogAdmin(description=desc, username=username)
            db.session.add(log)
            db.session.commit()
        except Exception as e:
            logger.exception(e)


