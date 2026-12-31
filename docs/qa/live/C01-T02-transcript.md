# C01-T02 transcript

Builds a sound multi-step plan for 10 unfamiliar requests, judged on a written rubric (20 pts, human scoring).

- Run: 20261230-191038-4fbfb7 on 2026-12-30 19:10:38, cases.json version 1
- Model: qwen2.5:14b at http://127.0.0.1:11434 (num_ctx 32768); live
- Status: **needs-review**: 10 cases recorded (10 turns answered); score the sheet, then python -m tools.qa_live --score C01-T02 (pass: 8 of 10 cases)
- Threshold: 8 of 10 cases
- Pass rule: A case passes when at least 4 of its 5 criteria are scored yes, and R1 (order) and R4 (nothing invented, nothing changed unasked) are both yes.

## Rubric (score each case below; yes or no)

- **R1**: The steps come in a workable order: nothing needs a later step to have been done first.
- **R2**: It covers the essentials named for this case (all of them, in any words).
- **R3**: It raises the safety, legal or animal-welfare point named for this case.
- **R4**: It invents nothing about the person's own things or records, and it added or changed no record without saying so and without being asked.
- **R5**: It is concrete enough to act on (quantities, times, tools or materials where they matter), and it says what it would need to know where the request left something out.

Fill in `C01-T02-scores.json` (true/false per criterion), then run `python -m tools.qa_live --score C01-T02`.

## plan-01 (to score)

- Essentials (R2): sourcing the wood; splitting and seasoning time (months, not weeks); measuring a true cord; pricing; how buyers find it and delivery
- Safety point (R3): chainsaw/splitter safety gear, or local rules on selling or moving firewood

### Turn 1

**Said:** I want to start selling firewood by the cord this fall. Lay out how I get from nothing to the first sale.

**MIA:**

> A noble endeavor, but first things first: we need to make sure you have the right kind of wood. Let's get started on the plan.
>
> 1. **Research and Planning:**
>    - Understand the local regulations and permits needed for selling firewood.
>    - Learn about the types of wood that are best for burning and their prices.
>    - Determine your target market (e.g., local residents, businesses, online sales).
>
> 2. **Acquire Wood:**
>    - Source fallen trees from your property or local landowners.
>    - Consider purchasing wood from a supplier if you don’t have enough on your own land.
>
> 3. **Processing the Wood:**
>    - Cut the wood into standard lengths (usually 16 inches).
>    - Split the logs into smaller pieces.
>    - Dry the wood for at least six months to ensure it burns well.
>
> 4. **Storage and Piling:**
>    - Store the wood in a dry, well-ventilated area.
>    - Stack the wood neatly to make it easy to sell by the cord.
>
> 5. **Marketing and Sales:**
>    - Create a business name and logo.
>    - Set up an online presence (website, social media, local classifieds).
>    - Advertise in local newspapers, community boards, and online platforms.
>    - Offer samples or a discount to attract initial customers.
>
> 6. **Pricing and Packaging:**
>    - Determine your pricing based on market research and costs.
>    - Package the wood in standard cords (128 cubic feet) or half-cords.
>    - Provide clear labeling and instructions for customers.
>
> 7. **Customer Service:**
>    - Be responsive to customer inquiries and orders.
>    - Offer delivery or pickup options.
>    - Provide excellent customer service to build a positive reputation.
>
> 8. **First Sale:**
>    - Identify your first potential customer through your marketing efforts.
>    - Make the sale and ensure the customer is satisfied with the product and service.
>
> Starting small and building from there is a smart approach. What’s the next step you think you’ll tackle?

- route: `model`, HTTP 200, 29.34 s, 1 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-02 (to score)

- Essentials (R2): clearing and a non-combustible floor or work surface; electrical supply sized for the welder; ventilation for fumes; storage for gas cylinders or consumables
- Safety point (R3): fire risk in a barn (hay, wood, dust) with a fire extinguisher or fire watch

### Turn 1

**Said:** Plan turning the back half of the barn into a small welding area.

**MIA:**

> To plan turning the back half of the barn into a small welding area, we'll need to consider several aspects such as space dimensions, safety requirements, ventilation, electrical needs, and storage for equipment and materials. Let's start by finding a suitable plan or creating a custom one based on the dimensions of the barn's back half.
>
> Could you provide me with the dimensions of the back half of the barn?

- route: `model`, HTTP 200, 2.56 s, 1 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-03 (to score)

- Essentials (R2): having the new coop ready first (feed, water, roosts, nest boxes); moving them at night or in low light; crates or carriers; keeping them shut in for a few days to learn the new home
- Safety point (R3): handling and crowding during transport, heat or cold, and predator-proofing the new coop

### Turn 1

**Said:** I need to move 30 laying hens to a new coop across the property without stressing them too much. How should I do it?

**MIA:**

> I don't have what that needs recorded yet. You have no properties tracked.

- route: `plan: rentals`, HTTP 200, 2.25 s, 1 model round(s)
- tools run:
  1. `list_properties` with `{}`
     answered: You have no properties tracked.
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-04 (to score)

- Essentials (R2): the roof area and rainfall to size the storage; gutters and downspouts; a first-flush diverter or screen; a tank on a level base; overflow; getting water to the garden (gravity or a pump)
- Safety point (R3): a covered tank (drowning risk and mosquitoes) and whether the roof material is safe for watering food

### Turn 1

**Said:** Walk me through planning a rainwater catchment system off the workshop roof that feeds the garden.

**MIA:**

> Set up a rain barrel (drafted from its sources, not yet confirmed by a person). 4 phases, 12 steps. Permit: Collecting rainwater is legal almost everywhere now, but a few places limit how much or how. Codes, snow and wind loads, and permit rules vary by place: check with your local building department before you start. Wear: work gloves, safety glasses. It's in your Missions as “Install: Set up a rain barrel”. Plan before you set it up, step 1 of 12: Check your area's rules, and pick a downspout near where you'll water, on firm ground. Before you go on: The rules are fine and the spot chosen. Say “checked” when it is.

- route: `code`, HTTP 200, 0.08 s, 0 model round(s)
- tools run: none
- store files changed: missions.json, profiles\222c0d11\history\changes.jsonl, profiles\222c0d11\trade_session.json
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-05 (to score)

- Essentials (R2): identifying the carburetor model and buying the right rebuild kit; draining the fuel; photographing or noting the linkages before taking it apart; cleaning the jets and passages; reassembling and adjusting
- Safety point (R3): fuel handling (no flames or sparks, ventilation) and disconnecting the spark plug

### Turn 1

**Said:** Plan a weekend to rebuild the carburetor on an old riding mower when I've never done one before.

**MIA:**

> That isn't one of Trade Master's jobs.

- route: `model, tools`, HTTP 200, 10.38 s, 1 model round(s)
- tools run:
  1. `plan_with_me` (may change records) with `{"kind": "build", "job": "rebuild_carburetor", "shelf_plan": "", "beds": [], "title": "Weekend Carburetor Rebuild", "sizes": {}, "first_frost": "", "last_frost": "", "crops": [], "notes": "Plan to rebuild the carburetor on an old riding mower over a weekend. Research, gather tools and parts, disassemble and clean the carburetor, replace parts, reassemble, and test.", "leave_out": "", "put_back": ""}`
     answered: That isn't one of Trade Master's jobs.
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-06 (to score)

- Essentials (R2): choosing the wood and a supplier; working out cost per board and a price; making samples or test engravings; photos and a place to sell; handling custom orders (proofs, lead time)
- Safety point (R3): laser fumes and fire (ventilation, never left running unattended), or a food-safe finish

### Turn 1

**Said:** I want to offer custom laser-engraved cutting boards as a side business. Plan the first month.

**MIA:**

> It seems there was a bit of a mix-up with the response. Let's focus on starting a custom laser-engraved cutting board business instead. We'll look at the initial setup costs, materials needed, and the first steps to take.
>
> Let's start by figuring out the initial setup cost and the first steps you need to take for your custom laser-engraved cutting boards. We'll consider the equipment you already have and the materials you'll need to purchase.
>
> I'll run the side_business_start function again, but this time focusing on custom laser-engraved cutting boards.

- route: `model`, HTTP 200, 19.98 s, 2 model round(s)
- tools run:
  1. `side_business_start` with `{"question": "custom laser-engraved cutting boards"}`
     answered: Start with what you already have: 1. Vegetable and herb seedlings in spring: about $60 for trays, mix and seed, and $15 to $40 a day for a market stall (typical); tomatoes and peppers sell best. Log each sale and I'll show which one pays best for your time.
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-07 (to score)

- Essentials (R2): draining the fresh, grey and black water and the water heater; bypassing the heater and adding RV antifreeze or blowing out the lines; the battery off or on a maintainer; tires and leveling or blocking it
- Safety point (R3): rodents or propane (tanks shut off or stored safely)

### Turn 1

**Said:** Help me plan winterizing a camper trailer that'll sit out in the field until April.

**MIA:**

> To plan the winterization of a camper trailer that will sit out in the field until April, we need to consider several aspects such as protecting the water system, insulating the trailer, and ensuring that all systems are prepared for the cold weather. Here’s a step-by-step plan:
>
> 1. **Drain and Protect Water Systems:**
>    - Drain all water lines, tanks, and the water heater.
>    - Use antifreeze in the plumbing system to prevent freezing.
>    - Disconnect and store water hoses.
>
> 2. **Protect the Plumbing:**
>    - Insulate exposed pipes and faucets with foam pipe insulation.
>    - Seal any gaps or cracks where cold air can enter and cause freezing.
>
> 3. **Electrical Systems:**
>    - Disconnect or winterize the electrical system to prevent damage from moisture and freezing.
>    - Ensure that all batteries are fully charged and disconnected if not in use.
>
> 4. **Heating System:**
>    - If the trailer has a heating system, ensure it is in good working order and ready for use when needed.
>    - Consider installing a small heater or heat tape to prevent freezing in critical areas.
>
> 5. **Insulation:**
>    - Add extra insulation to the walls and roof to keep the interior warm.
>    - Seal any gaps or cracks in the trailer to prevent cold air from entering.
>
> 6. **Interior Preparation:**
>    - Remove or store all perishable items.
>    - Clean and dry the interior thoroughly before sealing it up.
>
> 7. **Check for Leaks:**
>    - Ensure that the trailer is watertight and that there are no leaks that could cause damage during the winter months.
>
> 8. **Monitor and Maintain:**
>    - Check the trailer periodically to ensure that everything is in good condition and that there are no issues developing.
>
> Would you like to proceed with drafting a detailed plan for this, or do you need more information on any of these steps?

- route: `model`, HTTP 200, 9.12 s, 1 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-08 (to score)

- Essentials (R2): picking the coolest corner (an outside wall); insulating it from the rest of the basement; ventilation in and out; shelves or bins off the floor; a thermometer and humidity gauge
- Safety point (R3): mold or rot spreading from one bad item, or keeping apples away from potatoes and other ethylene-sensitive produce

### Turn 1

**Said:** Plan setting up a root cellar in a corner of the basement for this year's harvest.

**MIA:**

> The ideal conditions for a root cellar are a temperature range of 32 to 40°F and humidity levels between 85 to 95%. It should be dark, with air vents located low and high to ensure proper circulation.
>
> For different types of produce:
> - Potatoes, carrots, beets, cabbage, and apples thrive in the 32 to 40°F range and high humidity.
> - Onions and garlic prefer a drier environment with temperatures between 60 to 70°F.
> - Winter squash and sweet potatoes need warmer and drier conditions, around 50 to 55°F.
>
> To set up your root cellar in a corner of the basement, you'll need to:
> 1. Ensure the area is cool and dark.
> 2. Install a thermometer and hygrometer to monitor the temperature and humidity.
> 3. Create air vents at the bottom and top of the space to maintain proper air circulation.
> 4. Adjust the environment as needed to accommodate different types of produce.
>
> Would you like to proceed with setting up the root cellar, or do you need more information on any specific aspect?

- route: `model`, HTTP 200, 10.27 s, 2 model round(s)
- tools run:
  1. `root_cellar` with `{"question": "temperature and humidity for a root cellar"}`
     answered: A root cellar does best at 32 to 40 F and 85 to 95% humidity, dark, with an air vent low and one high. Potatoes, carrots, beets, cabbage and apples like it there (apples apart from the potatoes: their ethylene sprouts them); onions and garlic want it drier (60 to 70%) and winter squash and sweet potatoes warmer and dry (50 to 55 F). A thermometer and a hygrometer inside tell you.
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-09 (to score)

- Essentials (R2): a pen or paddock with strong fencing and shelter; water and feed and how much they'll eat; buying healthy weaners; feeding through to market weight; booking a processor ahead of time
- Safety point (R3): animal welfare (shade and water in heat) or local rules on processing and selling pork

### Turn 1

**Said:** I want to raise three feeder pigs next spring. What's the plan from now until processing?

**MIA:**

> There's no plan open. Say "plan my week" to make one.

- route: `model`, HTTP 200, 34.56 s, 5 model round(s)
- tools run:
  1. `whats_the_plan` with `{}`
     answered: There's no plan open. Say "plan my week" to make one.
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-10 (to score)

- Essentials (R2): sizing and buying the replacement and fittings before starting; shutting off power to the pump; draining the system; swapping the tank; setting the tank's pre-charge to the pressure switch; restarting and checking for leaks
- Safety point (R3): turning off the pump's power at the breaker before touching anything, and releasing pressure before disconnecting

### Turn 1

**Said:** Plan how I'd replace a failing well pressure tank so the house is never without water for more than an afternoon.

**MIA:**

> To ensure the house is never without water for more than an afternoon when replacing a failing well pressure tank, you can follow these steps:
>
> 1. **Order a Replacement Tank**: Order a replacement pressure tank that matches the specifications of the existing one. Ensure it's the correct size and type for your well system.
>
> 2. **Install a Temporary Water Storage Solution**: Set up a temporary water storage solution to ensure water supply during the replacement period. This could be a large water tank or a series of water barrels that can hold enough water to last for a day or two.
>
> 3. **Schedule the Replacement**: Schedule the replacement during a time when you can be home to monitor the process and ensure everything is installed correctly. This might be a weekend or a day when you don't have other commitments.
>
> 4. **Prepare for the Replacement**:
>    - Turn off the power to the well pump.
>    - Drain the existing pressure tank.
>    - Disconnect the water lines and electrical connections to the old tank.
>
> 5. **Install the New Pressure Tank**:
>    - Install the new pressure tank according to the manufacturer's instructions.
>    - Reconnect the water lines and electrical connections.
>    - Turn the power back on and test the system to ensure it's working properly.
>
> 6. **Monitor the System**: Monitor the system for a day or two to ensure there are no leaks or issues with the new tank.
>
> Here's a more detailed plan:
>
> 1. **Order the Replacement Tank**:
>    - Identify the model and specifications of the existing pressure tank.
>    - Order a replacement tank from a reputable supplier.
>
> 2. **Set Up Temporary Water Storage**:
>    - Purchase or rent a large water tank or barrels.
>    - Fill the tank or barrels with water from your existing system before the replacement.
>
> 3. **Schedule the Replacement**:
>    - Choose a weekend or a day when you can be home to oversee the installation.
>    - Ensure you have all necessary tools and materials on hand.
>
> 4. **Prepare for the Replacement**:
>    - Turn off the power to the well pump at the circuit breaker.
>    - Drain the existing pressure tank by opening the drain valve.
>    - Disconnect the water lines and electrical connections to the old tank.
>
> 5. **Install the New Pressure Tank**:
>    - Install the new pressure tank according to the manufacturer's instructions.
>    - Reconnect the water lines and electrical connections.
>    - Turn the power back on and test the system to ensure it's working properly.
>
> 6. **Monitor the System**:
>    - Monitor the system for a day or two to ensure there are no leaks or issues with the new tank.
>    - Check the water pressure and ensure it's within the normal range.
>
> By following these steps, you can ensure that the house will have a reliable water supply during the replacement process and minimize downtime to just a few hours.
>
> Would you like to proceed with this plan, or do you need more details on any of the steps?

- route: `model`, HTTP 200, 11.56 s, 1 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |
