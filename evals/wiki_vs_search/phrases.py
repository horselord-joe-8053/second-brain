"""Names and sentences for the made-up company. No real company, person or place."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Cause:
    """Something that breaks. Reports describe it in different words."""

    name: str
    wordings: tuple[str, str, str]
    quick_fix: str
    real_fix: str


CAUSES = (
    Cause("worn door seal", ("the rubber around the door had gone stiff", "the door gasket no longer sat flat", "warm air was creeping in past the door lining"), "softened the rubber with a hair dryer", "fitted a new door gasket"),
    Cause("blocked drain", ("the drain hole at the back was frozen shut", "the meltwater channel was plugged with ice", "water could not get out through the drain tube"), "poured warm water into the drain", "replaced the drain tube and its heater"),
    Cause("dirty condenser coils", ("the coils at the back were packed with dust", "a felt of lint covered the condenser", "the heat could not leave the unit because of grime on the coils"), "brushed the coils by hand", "removed the rear panel and cleaned the whole condenser"),
    Cause("worn fan motor", ("the fan bearing was running dry", "the fan motor was stalling", "the blower turned at half speed"), "oiled the fan bearing", "installed a new fan motor"),
    Cause("faulty temperature sensor", ("the thermistor read four degrees too low", "the temperature probe had drifted", "the sensor reported cold air that was not there"), "reset the sensor", "swapped the temperature probe"),
    Cause("loose wiring plug", ("a connector behind the panel had worked itself loose", "one plug of the harness was hanging by a pin", "the contact at the main cable was intermittent"), "pushed the plug back in", "crimped a new connector"),
    Cause("refrigerant leak", ("the cooling circuit had lost gas", "there was a pinhole in the evaporator pipe", "the pressure in the cooling loop was far too low"), "topped up the gas", "welded the pipe and refilled the circuit"),
    Cause("moisture on the control board", ("there were water marks on the circuit board", "the control board was corroded", "condensation had crept into the electronics"), "dried the board with compressed air", "replaced the control board and sealed its cover"),
    Cause("stuck water valve", ("the inlet valve did not close fully", "the water valve was jammed with scale", "the solenoid at the water inlet was sticking"), "tapped the valve free", "fitted a new inlet valve"),
    Cause("bent door hinge", ("the upper hinge had bent under the weight of the door", "the door hung three millimetres too low", "the hinge pin was out of line"), "tightened the hinge screws", "replaced the hinge and realigned the door"),
)
SYMPTOMS = ("food in the lower drawer went soft", "a puddle formed under the unit", "ice was building up on the back wall", "a loud hum kept the family awake", "the motor never switched off", "a warning light was blinking", "the milk turned sour after two days", "the display went blank from time to time")
BELIEFS = ("power cuts in the area", "customers overfilling the shelves", "the hot weather", "rough handling by the movers", "cheap extension cords")
RULES = (
    ("a new unit must stand upright for 24 hours before it is delivered", "the unit had been lying on its side until the morning of the delivery", "the unit had stood upright for a full day before the delivery"),
    ("a new unit must run a two-hour cooling test before it leaves the store", "the unit had left the store without its cooling test", "the slip of the two-hour cooling test was taped to the door"),
    ("the driver must level the feet of the unit in the customer's kitchen", "the driver had left before levelling the feet", "the driver had levelled the feet with a spirit level"),
)
REASONS = ("missing customs papers", "a strike at the port", "a broken moulding machine", "a wrong address on the labels", "a shortage of packaging foam", "an unpaid invoice on our side")
CITIES = ("Harborview", "Milbrook", "Santa Vela", "Eastmere", "Port Linden", "Graywater", "Oldcastle Bay", "Fernhill")
MODELS = ("Polaro 210", "Polaro 340", "Nevis Slim", "Nevis Duo", "Brisa 90", "Cubo XL", "Tundra Mini")
SUPPLIERS = ("Northvale Parts", "Delmora Components", "Kestrel Supply", "Ostrin Cooling", "Tamsin Metals", "Quillon Trade")
STREETS = ("Mill Lane", "Station Road", "Orchard Street", "Canal Side", "Market Square", "Hill Crescent", "Foundry Way", "Lakeshore Drive", "Chapel Row", "Garden Mall", "Bridge Street", "Quarry Road", "Sunset Plaza", "Willow Court", "Tannery Lane", "North Arcade", "Harbor Gate", "Elm Parade")
COMPANIES = ("Frostline Retail", "Coldwell and Sons", "Whitecap Kitchens", "Larder Lane", "Kitchen Harbor")
MONTHS = ("January", "February", "March", "April", "May", "June")

REPORT_FILLER = (
    "The customer was at home and showed me to the kitchen without delay.",
    "I put down a floor mat and moved the unit forward by about half a metre.",
    "The serial plate was readable and matched the paperwork.",
    "I measured the temperature in both compartments before touching anything.",
    "The kitchen is small, so working behind the unit took some patience.",
    "I took four photos and added them to the job folder.",
    "The customer asked how long a unit like this should last, and I gave the usual answer.",
    "All tools were accounted for when I left.",
    "I explained the settings once more and left the short guide on the counter.",
    "Parking was difficult, which cost me about fifteen minutes.",
    "The customer signed the form and kept the yellow copy.",
    "I ran the unit for half an hour and listened for anything unusual.",
    "The old parts went back to the van for recycling.",
    "A neighbour had been storing some of the food in the meantime.",
    "I wiped down the shelves before putting everything back.",
    "The wall socket was tested and gave a steady reading.",
)
EMAIL_FILLER = (
    "Thank you for your patience and for the friendly call last week.",
    "Our office hours have not changed, and the usual number still works.",
    "Please send the signed receipt back once the boxes have been counted.",
    "The boxes are marked with a green stripe this time, so they are easy to find.",
    "We have attached the packing list as a separate file.",
    "If anything is missing, please tell us within ten working days.",
    "The new price list will follow in a separate message.",
    "Our driver will call the store about one hour before arrival.",
    "Kindly check that the loading door is open from seven in the morning.",
    "We have also updated the contact person for invoices on your account.",
    "The items were checked twice before they were packed.",
    "Please keep the pallets, as we will collect them with the next delivery.",
    "We hope that the new shelves in your warehouse have arrived safely.",
    "As agreed, the parts are insured until your team signs for them.",
)
NOISE = {
    "Summer party": ("The staff party takes place in the courtyard behind the head office.", "Please tell the front desk whether you are bringing your family.", "There will be a barbecue, a salad table and a corner with games for children.", "Last year the band played too long, so this time the music stops at ten.", "Anyone who can lend a gazebo is asked to come forward.", "The company pays for the taxi home for everyone who helps to clean up.", "Vegetarian dishes are marked with a small green flag.", "The raffle money goes to the animal shelter again."),
    "Window displays": ("The spring displays come down at the end of the week.", "New posters show a picnic scene with baskets and blue blankets.", "Please hang them at eye level and not behind the plants.", "The lights in the window should stay on until nine in the evening.", "Old posters can go into the paper bin after the logo has been cut off.", "Two stores asked for a wider version, which is being printed now.", "Send one photo of the finished window to the marketing desk.", "The best window wins a breakfast for the whole team."),
    "Parking spaces": ("The parking area behind the store gets new markings this month.", "During the work, staff should use the public garage next door.", "The tickets can be handed in at the office for a refund.", "Two spaces near the entrance are kept free for customers with children.", "Bicycles now have a covered rack on the left side.", "The barrier opens with the same card as the staff entrance.", "Visitors get a day pass at the front desk.", "The painters expect to finish within four days if it stays dry."),
    "Training day": ("The next training day is about friendly conversations at the counter.", "We start at nine with coffee and end at four.", "Each team sends two people, so that the store stays open.", "The trainer brings short role plays and a quiz.", "Please bring one example of a conversation that went really well.", "Lunch is provided, and special diets can be arranged.", "The handouts will be shared afterwards for those who stay behind.", "Travel costs are paid back with the next salary."),
    "Uniforms": ("The new shirts have arrived in all sizes except extra small.", "They are dark green with a white name tag on the left.", "Please try them on before you take off the labels.", "The old shirts can be given to the charity box by the lockers.", "Everyone gets three shirts and one warm vest for the winter.", "Washing them at forty degrees keeps the color fresh.", "Name tags with spelling mistakes are replaced within a week.", "The vests are meant for the loading area and not for the sales floor."),
    "Coffee machine": ("The coffee machine in the break room has been replaced.", "It makes espresso, tea water and hot chocolate.", "Please empty the tray in the evening, because nobody else will.", "The beans are ordered by the front desk every second Tuesday.", "Milk is now in small cartons, which keeps the machine cleaner.", "A short guide hangs on the wall next to the cups.", "Those who prefer their own mug should write their name on it.", "The old machine goes to the football club around the corner."),
    "Local news": ("The town council has approved a new bus line past the shopping street.", "Buses are expected to run every twenty minutes from the autumn.", "Shop owners hope for more visitors on weekday afternoons.", "The square will be closed for two weekends while the stop is built.", "A market with flowers and cheese is planned for the opening.", "The mayor thanked the residents for their patience.", "Some neighbours are worried about noise in the early morning.", "Tickets will cost the same as on the existing lines."),
    "Price tags": ("The electronic price tags are being tested on the ground floor.", "They are updated from the office and do not need paper.", "During the test, please compare ten tags with the list every morning.", "The batteries should last for about five years.", "Customers have said that the numbers are easy to read.", "If a tag stays dark, hold it against the reader for a moment.", "The paper tags remain on the upper floor for now.", "We decide in the autumn whether all stores will get them."),
}
NOISE_CLOSING = (
    "Questions can go to the front desk, which will pass them on.",
    "Thank you all for the help so far.",
    "More details follow as soon as we have them.",
    "Please share this with colleagues who do not read their mail every day.",
    "The dates are also in the shared calendar.",
    "Suggestions are welcome until the end of the month.",
)
