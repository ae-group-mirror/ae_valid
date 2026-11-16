"""
data validation helper functions
================================

this module is pure Python and has no dependencies.


data validation and correction
------------------------------

:mod:`ae.valid`


the :mod:`ae.valid` namespace portion provides the helper functions :func:`correct_email` and
:func:`correct_phone`, which are useful to check if a string contains a valid email address or phone number.

they also allow you to automatically correct an email address or a phone number to a valid format.

.. note::
    the domain part of an email will be corrected to lowercase characters, additionally emails with all letters
    in uppercase will be converted into lowercase.

regular expressions are not working for all edge cases (see the answer to this SO question:
https://stackoverflow.com/questions/201323/using-a-regular-expression-to-validate-an-email-address) because RFC822
is very complex (even the reg expression recommended by RFC 5322 is not complete; there is also a more readable form
given in the informational RFC 3696). additionally a regular expression does not allow corrections. therefore this
function is using a procedural approach (using recommendations from RFC 822 and
https://en.wikipedia.org/wiki/Email_address).

"""
from string import ascii_letters, digits


__version__ = '0.3.5'


_ALPHA_NUM = frozenset(ascii_letters + digits)  # performant uppercase|lowercase letters A to Z and a to z, and digits


# pylint: disable=too-many-boolean-expressions,too-many-branches
def correct_email(email: str) -> str:
    """ check and correct email address from a user input (removing all comments).

    :param email:               email address to normalize and correct.
    :return:                    corrected/normalized/stripped email address.
    """
    if not email:  # email could be None, also shortcut if email == ""
        return ""

    in_local_part = True
    in_quoted_part = False
    in_comment = False
    local_part: list[str] = []
    domain_part: list[str] = []
    collect = local_part  # chars are appended to the local part until the first unquoted '@'
    domain_beg_idx = -1
    domain_end_idx = len(email) - 1
    last_ch = ch_before_comment = ''

    for idx, char in enumerate(email):
        if in_comment:
            if char == ')':
                in_comment = False
                last_ch = ch_before_comment
            continue
        if char in _ALPHA_NUM:  # fast path for the vast majority of characters
            collect.append(char)
            last_ch = char
            continue
        if char == '(' and not in_quoted_part and (
                (idx == 0 or email.find(')@', idx) >= 0) if in_local_part else
                (idx == domain_beg_idx or email.find(')', idx) == domain_end_idx)):
            ch_before_comment = last_ch
            in_comment = True
            continue
        next_ch = email[idx + 1:idx + 2]
        if char == '"' and (not in_local_part
                            or last_ch != '.' and idx and not in_quoted_part
                            or next_ch not in ('.', '@') and last_ch != '\\' and in_quoted_part):
            continue

        if char == '@' and in_local_part and not in_quoted_part:
            in_local_part = False
            domain_beg_idx = idx + 1
            collect = domain_part  # the '@' itself is the first char of the domain part
        elif ord(char) > 127 and in_local_part:
            pass  # international characters above U+007F
        elif char == '.' and in_local_part and not in_quoted_part and last_ch != '.' and idx and next_ch != '@':
            pass  # if not the first or last unless quoted, and does not appear consecutively unless quoted
        elif char in ('-', '.') and not in_local_part and (last_ch != '.' or char == '-') \
                and idx not in (domain_beg_idx, domain_end_idx):
            pass  # if not duplicated dot and not the first or last character in domain part
        elif (char in ' (),:;<>@[]'
              or char in '\\"' and last_ch == '\\'
              or char == '\\' and next_ch == '\\') \
                and in_quoted_part:
            pass  # in quoted part and in addition, a backslash or double-quote must be preceded by a backslash
        elif char == '"' and in_local_part:
            in_quoted_part = not in_quoted_part
        elif (char in "!#$%&'*+-/=?^_`{|}~"
              or char == '.' and (in_quoted_part or last_ch and last_ch != '.' and next_ch != '@')) \
                and in_local_part:
            pass  # special characters (in local part only and not at beg/end and no dup dot outside the quoted part)
        else:
            continue  # remove char from result/return-value

        collect.append(char)
        last_ch = char

    local = ''.join(local_part)
    if not any(map(str.islower, email)):  # all upper case (or no letters at all)
        local = local.lower()

    return local + ''.join(domain_part).lower()  # the domain part contains only ASCII lowercase characters


def correct_phone(phone: str, keep_1st_hyphen: bool = False) -> str:
    """ check and correct phone number from a user input (removing all invalid characters including spaces).

    :param phone:               phone number to check and correct.
    :param keep_1st_hyphen:     pass True to keep at least the first occurring hyphen character.
    :return:                    corrected/normalized phone number.
    """
    corr_phone = ''
    got_hyphen = False
    for idx, char in enumerate(phone or ""):      # allow empty/None phone number
        if char.isdigit():
            corr_phone += char
        elif keep_1st_hyphen and char == '-' and not got_hyphen:
            got_hyphen = True
            corr_phone += char
        else:
            if char == '+' and not corr_phone and not phone[idx + 1:].startswith('00'):
                corr_phone = '00'

    return corr_phone
