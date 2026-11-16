""" ae.valid unit tests """
from typing import cast


from ae.valid import correct_email, correct_phone


class TestOfflineEmailValidation:
    def test_correct_email_ampersand_in_local_part(self):
        assert correct_email("A@e@x@ample.com") == "A@example.com"

    def test_correct_email_arg_empty(self):
        assert correct_email("") == ""

    def test_correct_email_arg_none(self):
        assert correct_email(cast(str, cast(object, None))) == ""

    def test_correct_email_backslash_in_local_part(self):
        assert correct_email('this is "not" \\allowed@example.com') == "thisisnotallowed@example.com"

    def test_correct_email_check_special_chars_in_local_part(self):
        assert correct_email("john_smith@example.com") == "john_smith@example.com"
        assert correct_email("john?smith@example.com") == "john?smith@example.com"

    def test_correct_email_comments(self):  # test comments at begin or end of local and domain part
        assert correct_email("john.smith(comment)@example.com") == "john.smith@example.com"
        assert correct_email("(comment)john.smith@example.com") == "john.smith@example.com"
        assert correct_email("john.smith@example.com(comment)") == "john.smith@example.com"
        assert correct_email("john.smith@(comment)example.com") == "john.smith@example.com"
        assert correct_email(".john.smith@example.com") == "john.smith@example.com"
        assert correct_email("john.smith.@example.com") == "john.smith@example.com"
        assert correct_email("john.smith@.example.com") == "john.smith@example.com"
        assert correct_email("john.smith@example.com.") == "john.smith@example.com"

    def test_correct_email_domain_part_case(self):
        assert correct_email("test") == "test"
        assert correct_email("TesT") == "TesT"
        assert correct_email("TEST") == "test"

    def test_correct_email_dot_char(self):  # not the first or last char, and not appears consecutively
        assert correct_email(".john.smith@example.com") == "john.smith@example.com"
        assert correct_email("john.smith.@example.com") == "john.smith@example.com"
        assert correct_email("john..smith@example.com") == "john.smith@example.com"
        assert correct_email("john.smith@example..com") == "john.smith@example.com"

    def test_correct_email_dot_char_in_quoted(self):  # multiple dots quoted in local part
        assert correct_email('"john..smith"@example.com') == '"john..smith"@example.com'

    def test_correct_email_quoted_in_local_part(self):
        # quoted may exist as a dot separated entity within the local-part, or it may exist when the outermost
        # .. quotes are the outermost characters of the local-part
        assert correct_email('abc."def".xyz@example.com') == 'abc."def".xyz@example.com'
        assert correct_email('"abc"@example.com') == '"abc"@example.com'
        assert correct_email('abc"def"xyz@example.com') == "abcdefxyz@example.com"
        assert correct_email('"john(smith"@example.com') == '"john(smith"@example.com'

    def test_correct_email_space_char(self):
        # space and \"(),:;<>@[\] characters are allowed with restrictions (they are only allowed inside a quoted string
        # as described in the paragraph below, and in addition, a backslash or double-quote must be preceded
        # by a backslash);
        assert correct_email(" john.smith@example.com") == "john.smith@example.com"
        assert correct_email("john .smith@example.com") == "john.smith@example.com"
        assert correct_email("john.smith @example.com") == "john.smith@example.com"
        assert correct_email("john.smith@ example.com") == "john.smith@example.com"
        assert correct_email("john.smith@ex ample.com") == "john.smith@example.com"
        assert correct_email("john.smith@example .com") == "john.smith@example.com"
        assert correct_email("john.smith@example. com") == "john.smith@example.com"
        assert correct_email("john.smith@example.com ") == "john.smith@example.com"
        assert correct_email("john (smith@example.com") == "johnsmith@example.com"

    def test_correct_email_special_char_in_local_part(self):
        assert correct_email("#!$%&'*+-/=?^_`{}|~@example.org") == "#!$%&'*+-/=?^_`{}|~@example.org"

        email = '"()<>[]:,;@\\\\"!#$%&\'-/=?^_`{}| ~.a"@e.org'
        assert correct_email(email) == email

    def test_correct_email_unicode_in_local_part(self):  # international characters above U+007F
        assert correct_email("Ärnst.Hübner@example.com") == "Ärnst.Hübner@example.com"


class TestOfflinePhoneValidation:
    def test_correct_phone_arg_empty(self):
        assert correct_phone("") == ""

    def test_correct_phone_arg_none(self):
        assert correct_phone(cast(str, cast(object, None))) == ""

    def test_correct_phone_leading_plus(self):
        assert correct_phone("+4455667788  ") == "004455667788"

    def test_correct_phone_leading_plus_and_trailing_space(self):
        assert correct_phone("+004455667788") == "004455667788"

    def test_correct_phone_leading_space_and_plus(self):
        assert correct_phone(" +4455667788") == "004455667788"

    def test_correct_phone_removes_separators(self):
        assert correct_phone(" 44 5566/7788-123") == "4455667788123"

    def test_correct_phone_removes_separators_but_first_hyphen(self):
        assert correct_phone(" 44 5566/7788-123", keep_1st_hyphen=True) == "4455667788-123"

    def test_correct_phone_removes_spaces(self):
        assert correct_phone(" 44 5566/7788") == "4455667788"
