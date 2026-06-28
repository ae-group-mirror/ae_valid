""" ae.valid unit tests """
from typing import cast


from ae.valid import correct_email, correct_phone


class TestOfflineContactValidation:
    def test_correct_email(self):
        # edge cases: empty string or None as email
        assert correct_email(cast(str, cast(object, None))) == ""
        assert correct_email("") == ""

        assert correct_email("test") == "test"
        assert correct_email("TesT") == "TesT"
        assert correct_email("TEST") == "test"

        # special characters !#$%&'*+-/=?^_`{|}~; are allowed in local part
        assert correct_email("john_smith@example.com") == "john_smith@example.com"
        assert correct_email("john?smith@example.com") == "john?smith@example.com"

        # dot is not the first or last character unless quoted, and does not appear consecutively unless quoted
        assert correct_email(".john.smith@example.com") == "john.smith@example.com"
        assert correct_email("john.smith.@example.com") == "john.smith@example.com"
        assert correct_email("john..smith@example.com") == "john.smith@example.com"
        assert correct_email('"john..smith"@example.com') == '"john..smith"@example.com'
        assert correct_email("john.smith@example..com") == "john.smith@example.com"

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
        assert correct_email("john.smith@example.com  ") == "john.smith@example.com"
        assert correct_email("john(smith@example.com") == "johnsmith@example.com"
        assert correct_email('"john(smith"@example.com') == '"john(smith"@example.com'

        # comments at begin or end of local and domain part
        assert correct_email("john.smith(comment)@example.com") == "john.smith@example.com"
        assert correct_email("(comment)john.smith@example.com") == "john.smith@example.com"
        assert correct_email("john.smith@example.com(comment)") == "john.smith@example.com"
        assert correct_email("john.smith@(comment)example.com") == "john.smith@example.com"
        assert correct_email(".john.smith@example.com") == "john.smith@example.com"
        assert correct_email("john.smith.@example.com") == "john.smith@example.com"
        assert correct_email("john.smith@.example.com") == "john.smith@example.com"
        assert correct_email("john.smith@example.com.") == "john.smith@example.com"

        # international characters above U+007F
        assert correct_email("Heinz.Hübner@example.com") == "Heinz.Hübner@example.com"

        # quoted may exist as a dot separated entity within the local-part, or it may exist when the outermost
        # .. quotes are the outermost characters of the local-part
        assert correct_email('abc."def".xyz@example.com') == 'abc."def".xyz@example.com'
        assert correct_email('"abc"@example.com') == '"abc"@example.com'
        assert correct_email('abc"def"xyz@example.com') == "abcdefxyz@example.com"

        # tests from https://en.wikipedia.org/wiki/Email_address
        assert correct_email("ex-indeed@strange-example.com") == "ex-indeed@strange-example.com"
        assert correct_email("#!$%&'*+-/=?^_`{}|~@example.org") == "#!$%&'*+-/=?^_`{}|~@example.org"

        email = '"()<>[]:,;@\\\\"!#$%&\'-/=?^_`{}| ~.a"@e.org'
        assert correct_email(email) == email

        assert correct_email("A@e@x@ample.com") == "A@example.com"
        assert correct_email('this is "not" \\allowed@example.com') == "thisisnotallowed@example.com"

    def test_correct_phone(self):
        assert correct_phone(cast(str, cast(object, None))) == ""
        assert correct_phone("") == ""

        assert correct_phone("+4455667788") == "004455667788"

        assert correct_phone(" +4455667788") == "004455667788"

        assert correct_phone("+004455667788") == "004455667788"

        assert correct_phone(" 44 5566/7788") == "4455667788"

        assert correct_phone(" 44 5566/7788-123") == "4455667788123"

        assert correct_phone(" 44 5566/7788-123", keep_1st_hyphen=True) == "4455667788-123"
