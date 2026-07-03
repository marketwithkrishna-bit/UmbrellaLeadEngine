SEARCH_BOX_SELECTORS = [
    "#searchboxinput",
    "textarea[aria-label='Search Google Maps']",
    "input[aria-label='Search Google Maps']",
    "input[name='q']",
]

RESULT_PANEL_SELECTORS = [
    "div[aria-label='Search results']",
    "div[aria-label*='Search results']",
    "div[role='main']",
]

RESULT_LINK_SELECTORS = [
    "a[href*='/maps/place/']",
    "a[href*='maps/place/']",
]

COOKIE_ACCEPT_SELECTORS = [
    "button:has-text('Accept all')",
    "button:has-text('Accept')",
    "button:has-text('I agree')",
]

TITLE_SELECTORS = [
    "h1",
    "[role='heading']",
    "div[data-value]",
]

ADDRESS_SELECTORS = [
    "button[data-item-id='address']",
    "[data-item-id='address']",
    "[aria-label*='Address']",
    "[data-tooltip*='Address']",
]

CATEGORY_SELECTORS = [
    "[role='img']",
    "[data-item-id='authority']",
    "[data-item-id='category']",
]

WEBSITE_SELECTORS = [
    "a[href*='http']",
    "[data-item-id='authority'] a",
]

PHONE_SELECTORS = [
    "[aria-label*='Phone']",
    "[data-item-id='phone']",
    "[data-tooltip*='Phone']",
]
