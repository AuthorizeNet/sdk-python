"""Offline tests: no credentials or network needed.

Runs the SDK's real request-build / execute / response-parse path with
requests.post replaced by a canned gateway reply. Guards against regressions
in PyXB-X, lxml and requests on newer Pythons.
"""
import unittest
from unittest import mock

from authorizenet import apicontractsv1 as c
from authorizenet.apicontrollers import createTransactionController

RESPONSE = '''<?xml version="1.0" encoding="utf-8"?>
<createTransactionResponse xmlns="AnetApi/xml/v1/schema/AnetApiSchema.xsd">
<messages><resultCode>Ok</resultCode><message><code>I00001</code><text>Successful.</text></message></messages>
<transactionResponse><responseCode>1</responseCode><authCode>ABC123</authCode><transId>60123456789</transId></transactionResponse>
</createTransactionResponse>'''


class FakeResponse:
    encoding = None
    text = "﻿﻿﻿" + RESPONSE  # SDK strips the first 3 chars (BOM)

    def __bool__(self):
        return True


def build_request(country="US"):
    auth = c.merchantAuthenticationType()
    auth.name = "x"
    auth.transactionKey = "y"
    card = c.creditCardType()
    card.cardNumber = "4111111111111111"
    card.expirationDate = "2030-12"
    card.cardCode = "123"
    pay = c.paymentType()
    pay.creditCard = card
    addr = c.customerAddressType()
    addr.country = country
    txn = c.transactionRequestType()
    txn.transactionType = "authOnlyTransaction"
    txn.amount = "1.00"
    txn.payment = pay
    txn.billTo = addr
    req = c.createTransactionRequest()
    req.merchantAuthentication = auth
    req.transactionRequest = txn
    return req


class OfflineExecuteTest(unittest.TestCase):
    def test_execute_builds_request_and_parses_response(self):
        with mock.patch("requests.post", return_value=FakeResponse()) as post:
            ctl = createTransactionController(build_request("US"))
            ctl.execute()
        sent = post.call_args.kwargs["data"]
        self.assertIn(b"<country>US</country>", sent)
        self.assertNotIn(b"ns1:", sent)  # namespaces stripped before sending
        self.assertEqual("Ok", ctl._response.messages.resultCode)  # PyXB
        resp = ctl.getresponse()  # lxml.objectify
        self.assertEqual("Ok", resp.messages.resultCode)
        self.assertEqual(60123456789, resp.transactionResponse.transId)
        self.assertEqual("ABC123", resp.transactionResponse.authCode)


if __name__ == "__main__":
    unittest.main()
