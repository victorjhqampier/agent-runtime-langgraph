from Domain.Containers.DependencyInjection.CoreServices import CoreServices as Services
from Infrastructure.DynamoDbInfrastruture.DynamoDbSetting import DynamoDbSetting
from Infrastructure.Http.FakeApiServiceDeskInfra.FakeApiServiceDeskSetting import FakeApiServiceDeskSetting
from Infrastructure.Http.HttpClientHelper.HttpClientSetting import HttpClientSetting
from Infrastructure.Llms import EntrypointChatLlm
from Infrastructure.Rags.EntrypointRags import EntrypointRags
from Runtime.Ports.IChatLlmPort import IChatLlmPort
from Runtime.Ports.IRagPort import IRagPort

# ********************************************************************************************************
# * Copyright © 2026 Arify Labs - All rights reserved.
# *
# * Info                  : Runtime services composition root and LangGraph workflow registration.
# *
# * By                    : Victor Jhampier Caxi Maquera
# * Email/Mobile/Phone    : victorjhampier@gmail.com | 968991*14
# *
# * Creation date         : 01/01/2026
# *
# **********************************************************************************************************

class StartingDI:
    @classmethod
    async def add_services(cls) -> None:
        # -- Infrastructure Ports
        #------ This Use Entrypoint Implementations for Ports
        Services.add_singleton_factory(IChatLlmPort, EntrypointChatLlm)
        
        #------ This Use Entrypoint Implementations for Ports
        Services.add_singleton_factory(IRagPort, EntrypointRags)
        HttpClientSetting.add_services()
        FakeApiServiceDeskSetting.add_services()
        DynamoDbSetting.add_services()
        
        # # -- Application services
        # Services.add_singleton_factory(IRuntimeGraphPort, AttendIncidentWorkflow)