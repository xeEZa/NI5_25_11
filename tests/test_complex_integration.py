import pytest
from src.models import TenantSettlement
from src.models import ApartmentSettlement
from src.manager import Manager
from src.models import Parameters
from src.models import Bill


def test_apartment_costs_with_optional_parameters():
    manager = Manager(Parameters())
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2025-03-15',
        settlement_year=2025,
        settlement_month=2,
        amount_pln=1250.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-03-15',
        settlement_year=2024,
        settlement_month=2,
        amount_pln=1150.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-02-02',
        settlement_year=2024,
        settlement_month=1,
        amount_pln=222.0,
        type='electricity'
    ))

    costs = manager.get_apartment_costs('apartment-1', 2024, 1)
    assert costs is None

    costs = manager.get_apartment_costs('apart-polanka', 2024, 3)
    assert costs == 0.0

    costs = manager.get_apartment_costs('apart-polanka', 2024, 1)
    assert costs == 222.0

    costs = manager.get_apartment_costs('apart-polanka', 2025, 1)
    assert costs == 910.0
    
    costs = manager.get_apartment_costs('apart-polanka', 2024)
    assert costs == 1372.0

    costs = manager.get_apartment_costs('apart-polanka')
    assert costs == 3532.0
def test_get_apartment_costs():
    parameters = Parameters()
    manager = Manager(parameters)

    
    assert manager.get_apartment_costs("apart-polanka", 2025, 1) == 910.0

    
    assert manager.get_apartment_costs("apart-polanka", 2025, 2) == 0.0

    
    assert manager.get_apartment_costs("apart-polanka", 2024, 1) == 0.0

    assert manager.get_apartment_costs("nieistniejace-mieszkanie", 2025, 1) is None
def test_create_apartment_settlement():
    manager = Manager(Parameters())

    settlement = manager.create_apartment_settlement('apart-polanka', 2025, 1)
    assert isinstance(settlement, ApartmentSettlement)
    assert settlement.apartment == 'apart-polanka'
    assert settlement.year == 2025
    assert settlement.month == 1
    assert settlement.total_bills_pln == 910.0
    assert settlement.total_rent_pln == 4200.0
    assert settlement.total_due_pln == 5110.0
    assert settlement.balance_pln == -910.0

    empty_settlement = manager.create_apartment_settlement('apart-polanka', 2025, 2)
    assert isinstance(empty_settlement, ApartmentSettlement)
    assert empty_settlement.apartment == 'apart-polanka'
    assert empty_settlement.total_bills_pln == 0.0
    assert empty_settlement.total_rent_pln == 4200.0
    assert empty_settlement.total_due_pln == 4200.0
    assert empty_settlement.balance_pln == 0.0

    assert manager.create_apartment_settlement('nieistniejace-mieszkanie', 2025, 1) is None

def test_create_tenant_settlements():
    manager = Manager(Parameters())
    apartment_settlement = manager.create_apartment_settlement('apart-polanka', 2025, 1)
    tenant_settlements = manager.create_tenant_settlements(apartment_settlement)

    assert len(tenant_settlements) == 3
    assert all(isinstance(s, TenantSettlement) for s in tenant_settlements)

    by_tenant = {s.tenant: s for s in tenant_settlements}

    assert by_tenant['tenant-1'].month == 1
    assert by_tenant['tenant-1'].year == 2025
    assert by_tenant['tenant-1'].rent_pln == 1500.0
    assert by_tenant['tenant-1'].bills_pln == 303.33
    assert by_tenant['tenant-1'].total_due_pln == 1803.33
    assert by_tenant['tenant-1'].balance_pln == -1803.33

    assert by_tenant['tenant-2'].bills_pln == 303.33
    assert by_tenant['tenant-2'].total_due_pln == 1703.33

    assert by_tenant['tenant-3'].bills_pln == 303.33
    assert by_tenant['tenant-3'].total_due_pln == 1603.33

    manager_single = Manager(Parameters())
    manager_single.tenants = {'tenant-1': manager_single.tenants['tenant-1']}
    single_apartment_settlement = manager_single.create_apartment_settlement('apart-polanka', 2025, 1)
    single_tenant_settlements = manager_single.create_tenant_settlements(single_apartment_settlement)

    assert len(single_tenant_settlements) == 1
    assert single_tenant_settlements[0].tenant == 'tenant-1'
    assert single_tenant_settlements[0].bills_pln == 910.0
    assert single_tenant_settlements[0].total_due_pln == 2410.0

    manager_empty = Manager(Parameters())
    manager_empty.tenants = {}
    empty_apartment_settlement = manager_empty.create_apartment_settlement('apart-polanka', 2025, 1)
    empty_tenant_settlements = manager_empty.create_tenant_settlements(empty_apartment_settlement)

    assert empty_tenant_settlements == []

def test_apartment_costs_invalid_month():
    manager = Manager(Parameters())

    with pytest.raises(ValueError):
        manager.get_apartment_costs('apart-polanka', 2025, 13)

    with pytest.raises(ValueError):
        manager.get_apartment_costs('apart-polanka', 2025, 0)

    with pytest.raises(ValueError):
        manager.get_apartment_costs('apart-polanka', 2025, -1)