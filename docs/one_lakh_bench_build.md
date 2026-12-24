# ₹1,00,000 reference build: EEG-controlled single-knee bench prototype

**Scope:** one powered knee mechanism on a rigid test stand. A person may wear the separate, battery-powered EEG electrodes while the motor drives the stand-mounted mechanism. This budget does **not** establish a safe powered human-worn exoskeleton or a medical rehabilitation device.

**Budget conditions:** use an existing laptop; have access to a current-limited laboratory supply for first power-up; obtain a local fabrication quote of no more than ₹20,000; confirm the exact DC contactor and emergency-stop variants before purchase. Prices and stock were checked on 24 December 2026 and can change. Amounts without a linked listing are planning allowances, not vendor quotes.

## Complete budget

| Group | Included components | Cap (₹) |
| --- | --- | ---: |
| EEG acquisition | NPG Lite Beast, 10 gold cup electrodes, conductive paste, fabric retention | 22,000 |
| Controller and gait sensing | NUCLEO-F446RE, Mini-B USB cable, 2 IMUs, knee-angle sensor, 2 foot sensors, ADC, 2 limit switches, current sensor, small parts | 9,000 |
| Powered knee and supplies | 24 V geared motor, MD30C driver, 24 V motor and control supplies, logic converter | 20,000 |
| Independent motor cutoff | 2NC E-stop, DC contactor, fuse and holder, manual-reset control parts | 10,000 |
| Mechanical assembly | Aluminium rails, pivot, bearings, motor mount, coupling, cuffs, straps, padding, rigid stops, cover, stand, machining and fasteners | 20,000 |
| Electrical assembly | Enclosure, power and sensor cables, terminals, glands and crimp lugs | 4,000 |
| Test meter | Multimeter and small test consumables; current-limited supply accessed from a lab | 3,000 |
| **Subtotal** | | **88,000** |
| **Backup reserve** | Shipping, replacements and quote variation | **12,000** |
| **Maximum budget** | | **1,00,000** |

## Named parts and substitutions

| Original expensive component | ₹1 lakh component and quantity | Evidence / planning price | Function retained and constraint |
| --- | --- | --- | --- |
| OpenBCI Cyton, dongle and cap | [Upside Down Labs NPG Lite Beast Pack](https://store.upsidedownlabs.tech/product/npg-lite-beast/), 1; [gold cup electrodes, pack of 10](https://store.upsidedownlabs.tech/product/gold-cup-electrodes-pack-of-10/), 1; [Ten20 conductive paste](https://store.upsidedownlabs.tech/product-category/accessories/), 1; elastic cap/retention, 1 | ₹16,999 + ₹2,999 + ~₹1,000 + ~₹1,000 = ~₹22,000 | Six simultaneous raw biosignal channels, battery power and wireless BLE to a PC. The [Chords data path](https://docs.upsidedownlabs.tech/software/chords/chords-web/index.html) is 12-bit/500 Hz; this is less EEG resolution than Cyton's 24-bit front end. Motor-intention classification must be measured, not assumed. |
| MyActuator RMD-X8-P20-120-E | [Sewa 24 V, 250 W, 25 RPM worm-geared motor](https://sewacdcmotor.com/shop/pmdc-250w-24v-25rpm-720-kg-cm-worm-gear-motor-160), 1; [Cytron MD30C R2 brushed-motor driver](https://robu.in/product-category/cytron-motor-drivers/), 1 | ₹8,820 + ₹3,869 | Reversible controlled knee motion on a stand. Seller torque is unverified for this assembly; the 5.5 kg worm motor is unsuitable as a direct human-worn substitute. The driver accepts PWM/direction instead of CAN. |
| Mean Well RSP-750-48 | [Mean Well LRS-600-24, 24 V 25 A](https://www.dnatechindia.com/meanwell-lrs-600-24-24v-ac-dc-converter-smps-buy-in-india.html?limit=50&page=3), 1 | ₹5,015 including GST | Motor supply matched to the 24 V motor. Size the fuse and cable for the actual motor and driver. |
| Mean Well HDR-30-24 | [Mean Well HDR-30-24, 24 V 1.5 A](https://www.dnatechindia.com/meanwell-hdr-30-24-smps-buy-in-india.html), 1; 24 V-to-5 V buck converter, 1 | ₹1,355 + allowance | Separate control/contactor power. Verify the selected contactor coil consumption against this supply. |
| Omron G9SE-201 safety relay | Hardwired 24 V motor-cutoff loop using [Omron A22NE-L-PD02-N 2NC E-stop](https://www.industrybuying.com/push-button-switches-omron-FAM230534), 1; [Albright SW80 DC contactor, 24 V continuous-duty coil variant](https://www.indiamart.com/master-electronics/dc-contactor.html), 1; manual-reset pushbutton and control relay, 1 each; DC-rated fuse and enclosed holder, 1 set | E-stop ~₹4,837; SW80 indicative quote ~₹3,200; remaining parts allowance within ₹10,000 | A physical stop removes motor power without Python or the STM32. This is **not** equivalent to a diagnosed/certified G9SE safety system. The exact contactor coil, DC breaking rating and genuine source require confirmation. |
| Allegro ACS773 sensor IC | [ACS758LCB-050B 50 A current-sensor module](https://probots.co.in/mcu-758-acs758lcb-050b-50a-bidirectional-hall-effect-current-sensor-module.html), 1 | ~₹440 | Motor-current monitoring. Scale its output for the STM32 ADC; do not treat it as the independent fuse. |
| Main controller | [ST NUCLEO-F446RE](https://amelectronics.in/product/nucleo-f446re-stm32-development-board-arm-cortex-m4-with-arduino-st-morpho-headers/), 1; USB-A to **Mini-B** data cable, 1 | ₹2,549 + cable allowance | Retains the existing STM32 firmware architecture. ST specifies [USB Mini-B](https://www.st.com/resource/en/data_brief/nucleo-f446re.pdf), not Micro-B. |
| Gait and joint feedback | GY-521 / MPU-6050 IMU, 2; [AS5600 plus diametric magnet](https://probots.co.in/magnetic-encoder-sensor-as5600.html), 1 set; [Tekscan FlexiForce A201-100](https://geekobot.in/in/products/tekscan-flexiforce-a201-100-force-sensor-0-100-lb-range-3-pin-square-connector), 2; ADS1115 module, 1; Omron SS-5GL2-F-2 limit switch, 2; 10 kΩ resistors, 2 | AS5600 ₹149; foot sensors ₹2,069 each; other items within ₹9,000 controller/sensor cap | Thigh/shank motion, absolute knee angle, heel/forefoot contact and end-of-travel sensing. Knee angle also supplies joint speed by differentiation, replacing the integrated actuator's encoder function at the joint. |
| Custom structure | 6061-T6 thigh/shank rails, pivot shaft, 2 bearings, motor plate, output coupling, 2 cuffs, straps/buckles, EVA foam, 2 rigid stops, cover, rigid test stand, M4/M6/M8 fasteners | **₹20,000 local fabrication ceiling**, quote required | Supports the powered bench rig and gait-sensor mounting. The seller motor's hollow output and 5.5 kg mass must be accounted for in the stand and coupling design. |
| Assembly and test | Enclosure, motor wire, sensor wire, connectors, terminals, crimp lugs, glands, digital multimeter; access to a current-limited laboratory supply | ₹4,000 + ₹3,000 allowance | Enclosed wiring and controlled first power-up. A 0–30 V, 5 A bench supply, if unavailable from a lab, costs roughly [₹5,400](https://www.industryguru.in/product/htc-instruments-dc-3005-dc-5a-linear-power-supply) and reduces the backup reserve. |

## How every system function works

1. **EEG:** Place suitable scalp cup electrodes at measured 10–20 positions including C3/Cz/C4, with reference and common electrodes as the NPG documentation requires. The battery-powered NPG Lite sends six raw channels to the laptop by BLE. Keep the EEG electronics disconnected from chargers and wired motor electronics during recording.
2. **Intention and AI:** Python records labelled rest and attempted-movement trials, checks signal quality and artifacts, extracts features, and tests a subject-specific classifier. A prediction is only a *request*, never a direct motor command. If accuracy or confidence is inadequate, the actuator remains inhibited while the EEG feature still records and reports data.
3. **Gait:** Two IMUs measure thigh and shank motion; the AS5600 measures knee angle; two foot sensors measure heel and forefoot contact. Python derives gait phase and displays the sensor and model outputs. A bench mechanism can reproduce these events; it does not validate walking rehabilitation.
4. **Real-time control:** The laptop sends a bounded request over USB serial to the NUCLEO-F446RE. The STM32 checks heartbeat, limits, angle, current, sensor validity and stop state, then drives the MD30C with PWM and direction. The angle sensor closes the joint-position loop.
5. **Independent stop:** A normally closed, latching E-stop opens the DC-contactor coil circuit. The contactor removes 24 V motor power independently of the laptop and STM32. The reset button must not restart motion by itself; software must require a separate deliberate arm action. A DC-rated fuse and rigid mechanical stops provide additional layers.
6. **Dashboard:** The existing Python dashboard can plot EEG, classifier output, knee angle, foot contact, current, faults and session data. Software licenses are not included in the hardware budget.

## Important performance boundary

This is a **feature-complete research demonstration on a stand**, not a substitute for the original human-worn design. The lower-cost EEG front end may struggle with movement-intention decoding, especially during movement artifacts. The worm gearbox is heavy, can resist back-driving, and can trap a leg when unpowered. The low-cost hardwired stop lacks the diagnostics of the original safety relay. Do not attach the powered mechanism to a person or use it for treatment. Human-worn powered use needs a new actuator/mechanical design, formal risk assessment, appropriate safety architecture and supervised validation; those costs are outside ₹1 lakh.

**Equivalence check before buying:** The substitute parts do not have the original parts' measured accuracy, torque-speed behavior, communications telemetry or safety certification. The motor seller does not publish stall current for this exact motor, and [Cytron warns that stall current and regenerative braking can exceed driver or switching-supply limits](https://my.cytron.io/tutorial/motor-driver-power-supply-regenerative-stall-current). Confirm stall current, regenerative-energy handling and mechanical load with the suppliers before locking the motor-driver-supply combination or spending the reserve.
