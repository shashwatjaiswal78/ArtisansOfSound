"""The "Cities we serve" page (/cities-we-serve/), linked from the footer only.
Edit CITIES to add or remove a city. A city links to its own page if one exists; otherwise it is plain text.
This list does not create any city pages and does not change the wedding city pages."""
import os
import build_landing as B

CITIES = {
    "North India": ["Agra", "Aligarh", "Amritsar", "Bareilly", "Chandigarh", "Dehradun", "Delhi", "Faridabad", "Ghaziabad",
                    "Gorakhpur", "Greater Noida", "Gurugram", "Jalandhar", "Jammu", "Jhansi", "Kanpur", "Lucknow", "Ludhiana",
                    "Meerut", "Moradabad", "Mussoorie", "Noida", "Prayagraj", "Saharanpur", "Shimla", "Srinagar", "Varanasi"],
    "West India": ["Ahmedabad", "Ajmer", "Aurangabad", "Bikaner", "Goa", "Jaipur", "Jodhpur", "Kota", "Mumbai", "Nagpur",
                   "Nashik", "Navi Mumbai", "Pune", "Rajkot", "Surat", "Thane", "Udaipur", "Vadodara"],
    "South India": ["Bengaluru", "Chennai", "Coimbatore", "Hyderabad", "Kochi", "Madurai", "Mangaluru",
                    "Thiruvananthapuram", "Tiruchirappalli", "Vijayawada", "Visakhapatnam"],
    "East and North-East India": ["Bhubaneswar", "Guwahati", "Jamshedpur", "Kolkata", "Patna", "Ranchi", "Siliguri"],
    "Central India": ["Bhopal", "Gwalior", "Indore", "Jabalpur", "Raipur", "Ujjain"],
}

def page_for(city):
    """The city's general page if there is one, else its wedding page, else None."""
    slug = city.lower().replace(" ", "-")
    for path in (f"cities/{slug}", f"wedding/{slug}"):
        if os.path.exists(os.path.join(B.ROOT, path, "index.html")):
            return f"/{path}/"
    return None

def build():
    """Run after the other builders, so the city pages it links to exist."""
    url = f"{B.SITE}/cities-we-serve/"
    sections = ""
    for region, cities in CITIES.items():
        chips = ""
        for c in cities:
            href = page_for(c)
            chips += f'<li><a href="{href}">{B.esc(c)}</a></li>' if href else f"<li>{B.esc(c)}</li>"
        sections += f'    <section class="asec"><h2>{B.esc(region)}</h2><ul class="achips cserve">{chips}</ul></section>\n'
    body = ('    <style>.cserve a{text-decoration:underline!important;text-underline-offset:3px;font-weight:700}</style>\n'
            '    <p class="kicker">Across India</p>\n    <h1 class="uh">Cities we serve</h1>\n'
            '    <p class="alead">We book artists for weddings, corporate events and parties across India. '
            'Underlined cities have their own page.</p>\n' + sections +
            '    <div class="ucta"><h2>Don\'t see your city?</h2><p>Send us the city, venue and date. We will check availability and send a quote.</p>'
            '<div class="ask"><a class="dark-pill" href="/#enquiry">Get a quote</a></div></div>\n')
    B.write(["cities-we-serve"], B.shell(url, "Cities we serve | Artist Bridge",
        "Cities across India where Artist Bridge books singers, bands, DJs, anchors and other artists for events.",
        [("Home", "/"), ("Cities we serve", "/cities-we-serve/")], body))
    return [f"<url><loc>{url}</loc></url>"]
