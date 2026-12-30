"""Product catalogue of the Swag Labs demo shop, as shown on the Products page."""

BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"
BOLT_T_SHIRT = "Sauce Labs Bolt T-Shirt"
FLEECE_JACKET = "Sauce Labs Fleece Jacket"
ONESIE = "Sauce Labs Onesie"
RED_T_SHIRT = "Test.allTheThings() T-Shirt (Red)"

# Default display order, i.e. sorted by name A to Z.
ALL_PRODUCTS: list[str] = [
    BACKPACK,
    BIKE_LIGHT,
    BOLT_T_SHIRT,
    FLEECE_JACKET,
    ONESIE,
    RED_T_SHIRT,
]

# Default display prices, in the same order as ALL_PRODUCTS.
ALL_PRICES: list[str] = ["$29.99", "$9.99", "$15.99", "$49.99", "$7.99", "$15.99"]
