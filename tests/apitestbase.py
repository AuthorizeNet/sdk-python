'''
Created on Jul 15, 2015

@author: egodolja
'''

import unittest
import datetime
from decimal import *
import random

try:
    from ConfigParser import SafeConfigParser
except ImportError:
    from configparser import ConfigParser as SafeConfigParser  # SafeConfigParser removed in Python 3.12
    
from authorizenet import apicontractsv1, apicontrollersbase
from authorizenet.utility import *
#from authorizenet.apicontractsv1 import CTD_ANON
from authorizenet import utility

class ApiTestBase(unittest.TestCase):

    def assertOk(self, response):
        """Assert resultCode == Ok, and show the gateway's code/text when it is not."""
        result = response.messages.resultCode
        if result != 'Ok':
            detail = '; '.join('%s: %s' % (m.code, m['text']) for m in response.messages.message)  # m.text is lxml's own-text, not the <text> child
            self.fail("gateway returned %s -> %s" % (result, detail))

    def setUp(self):
        utility.helper.setpropertyfile('anet_python_sdk_properties.ini')
        
        self.amount = str(round(random.random()*100, 2))
       
        self.merchantAuthentication = apicontractsv1.merchantAuthenticationType()       
        
        self.merchantAuthentication.name = utility.helper.getproperty('api.login.id')
        if self.merchantAuthentication.name == None:
            self.merchantAuthentication.name = utility.helper.getproperty('api_login_id')
        
        self.merchantAuthentication.transactionKey = utility.helper.getproperty('transaction.key')
        if self.merchantAuthentication.transactionKey == None:
            self.merchantAuthentication.transactionKey = utility.helper.getproperty('transaction_key')
        
        self.ref_id = 'Sample'
        
        self.dateOne = datetime.date.today() + datetime.timedelta(days=1)  # start date must not be in the past
#        self.interval = CTD_ANON()
#        self.interval.length = 1
#        self.interval.unit = 'months'
        self.paymentScheduleOne = apicontractsv1.paymentScheduleType()
        self.paymentScheduleOne.interval = apicontractsv1.paymentScheduleTypeInterval()
        
        self.paymentScheduleOne.interval.length = 1
        self.paymentScheduleOne.interval.unit = 'months'
        
        self.paymentScheduleOne.startDate = self.dateOne
        self.paymentScheduleOne.totalOccurrences = 12
        self.paymentScheduleOne.trialOccurrences = 1
        
        self.creditCardOne = apicontractsv1.creditCardType()
        self.creditCardOne.cardNumber = "4111111111111111"
        self.creditCardOne.expirationDate = "%d-12" % (datetime.date.today().year + 2)  # card must not be expired
        
        self.payment = apicontractsv1.paymentType()
        self.payment.creditCard = self.creditCardOne
        
        self.customerOne = apicontractsv1.nameAndAddressType()
        self.customerOne.firstName = "John" + str(random.randint(0, 10000))
        self.customerOne.lastName = "Smith"
        
        self.customerData = apicontractsv1.customerDataType()
        self.customerData.id = "99999456654"
        
        self.subscriptionOne = apicontractsv1.ARBSubscriptionType()
        self.subscriptionOne.paymentSchedule = self.paymentScheduleOne
        self.subscriptionOne.amount = Decimal(str(round(random.random()*100, 2)))
        self.subscriptionOne.trialAmount = Decimal(str(round(random.random()*100, 2)))
        self.subscriptionOne.payment = self.payment
        self.subscriptionOne.billTo = self.customerOne

        self.order = apicontractsv1.orderType()
        self.order.invoiceNumber = "INV-21345"
        self.order.description = "Product description"
        
        self.billTo = apicontractsv1.customerAddressType()
        self.billTo.firstName = "Ellen"
        self.billTo.lastName = "Johnson"
        self.billTo.company = "Souveniropolis"
        self.billTo.address = "14 Main St"
        self.billTo.city = "Seattle"
        self.billTo.state = "WA"
        self.billTo.zip = "98122"
        self.billTo.country = "USA"
       
    
        
