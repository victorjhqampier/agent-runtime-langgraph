from Domain.Commons.CoreServices import CoreServices as Services
from Domain.Commons.DependencyContainer import _dependencyContainer as DependencyContainer
from Infrastructure.HttpClientHelper.HttpClientConnector import HttpClientConnector

# ********************************************************************************************************
# * Copyright © 2025 Arify Labs - All rights reserved.
# *
# * Info                  : HttpClientSetting injection Handler.
# *
# * By                    : Victor Jhampier Caxi Maquera
# * Email/Mobile/Phone    : victorjhampier@gmail.com | 968991714
# *
# * Creation date         : 20/10/2024
# *
# **********************************************************************************************************


class HttpClientSetting:
    @classmethod
    def add_services(self) -> None:
        connector = HttpClientConnector(timeout_sec=25)
        Services.add_singleton_instance(connector)
