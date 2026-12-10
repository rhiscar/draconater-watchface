"""Generate res/raw/watchface.xml, strings and manifest for the Draconater watch face."""
import os, sys
from gen_assets import THEMES, EYE_W, EYE_H, EYE_CX, EYE_CY
from xml.sax.saxutils import escape

P = sys.argv[1]
PRIMARY = '[CONFIGURATION.theme.0]'
ACC_A = '[CONFIGURATION.theme.1]'
ACC_B = '[CONFIGURATION.theme.2]'
DECO = '[CONFIGURATION.theme.3]'
WHITE = '#F2FFFFFF'

CITIES = [  # id, label shown on face, IANA zone, label in the settings list
    ('sao_paulo', 'SÃO PAULO', 'America/Sao_Paulo', 'São Paulo'),
    ('london', 'LONDON', 'Europe/London', 'Londres'),
    ('paris', 'PARIS', 'Europe/Paris', 'Paris'),
    ('new_york', 'NEW YORK', 'America/New_York', 'Nova Iorque'),
    ('los_angeles', 'LOS ANGELES', 'America/Los_Angeles', 'Los Angeles'),
    ('tokyo', 'TOKYO', 'Asia/Tokyo', 'Tóquio'),
    ('dubai', 'DUBAI', 'Asia/Dubai', 'Dubai'),
    ('sydney', 'SYDNEY', 'Australia/Sydney', 'Sydney'),
]

HIDE_AMBIENT = '<Variant mode="AMBIENT" target="alpha" value="0"/>'


def label(x, y, w, h, txt, size, color, font='rajdhani_semibold', name='label', ambient_hide=True, alpha=255):
    v = HIDE_AMBIENT if ambient_hide else ''
    return f'''<PartText x="{x}" y="{y}" width="{w}" height="{h}" name="{name}" alpha="{alpha}">
  {v}
  <Text align="CENTER"><Font family="{font}" size="{size}" color="{color}">{escape(txt)}</Font></Text>
</PartText>'''


def value_text(x, y, w, h, expr, fmt, size, color, font='rajdhani_bold', name='value', ambient_hide=True):
    v = HIDE_AMBIENT if ambient_hide else ''
    return f'''<PartText x="{x}" y="{y}" width="{w}" height="{h}" name="{name}">
  {v}
  <Text align="CENTER"><Font family="{font}" size="{size}" color="{color}"><Template>{escape(fmt)}<Parameter expression="{escape(expr)}"/></Template></Font></Text>
</PartText>'''


city_options = []
for cid, face, tz, _ in CITIES:
    city_options.append(f'''<ListOption id="{cid}">
  <Group x="0" y="0" width="450" height="450" name="world_{cid}">
    {label(105, 260, 240, 26, face, 20, ACC_B, name='city_' + cid, alpha=217, ambient_hide=False)}
    <DigitalClock x="105" y="282" width="240" height="42">
      <Localization timeZone="{tz}"/>
      <TimeText format="hh:mm" hourFormat="SYNC_TO_DEVICE" align="CENTER" x="0" y="0" width="240" height="42">
        <Font family="orbitron_bold" size="34" color="{ACC_B}"/>
      </TimeText>
    </DigitalClock>
  </Group>
</ListOption>''')
city_list_cfg = '\n'.join(f'<ListOption id="{cid}" displayName="@string/city_{cid}"/>' for cid, *_ in CITIES)

# Temperature, always shown in Celsius (converted if the watch is set to Fahrenheit)
temp = f'''<Condition>
  <Expressions>
    <Expression name="fahrenheit"><![CDATA[[WEATHER.IS_AVAILABLE] && [WEATHER.TEMPERATURE_UNIT] == 2]]></Expression>
    <Expression name="celsius"><![CDATA[[WEATHER.IS_AVAILABLE]]]></Expression>
  </Expressions>
  <Compare expression="fahrenheit">
    <Group x="0" y="0" width="450" height="450" name="tempF">
      {value_text(115, 349, 220, 44, 'round(([WEATHER.TEMPERATURE] - 32) * 5 / 9)', '%s°C', 32, WHITE, font='orbitron_bold', name='temp_f')}
    </Group>
  </Compare>
  <Compare expression="celsius">
    <Group x="0" y="0" width="450" height="450" name="tempC">
      {value_text(115, 349, 220, 44, '[WEATHER.TEMPERATURE]', '%s°C', 32, WHITE, font='orbitron_bold', name='temp_c')}
    </Group>
  </Compare>
  <Default>
    <Group x="0" y="0" width="450" height="450" name="tempNA">
      {label(115, 349, 220, 44, '--°C', 32, WHITE, font='orbitron_bold', name='temp_na')}
    </Group>
  </Default>
</Condition>'''

# Phone battery: complication slot on the right side. Slot origin = (300, 40); face centre is (225,225)
SX, SY, SW, SH = 300, 40, 140, 370
CX, CY = 225 - SX, 225 - SY
phone_label = label(-6, 234, 84, 24, 'PHONE', 18, ACC_B, name='phone_label', alpha=230)
phone = f'''<ComplicationSlot x="{SX}" y="{SY}" width="{SW}" height="{SH}" slotId="0"
    supportedTypes="RANGED_VALUE SHORT_TEXT" displayName="@string/slot_phone" isCustomizable="TRUE">
  <DefaultProviderPolicy defaultSystemProvider="EMPTY" defaultSystemProviderType="SHORT_TEXT"/>
  <BoundingBox x="0" y="0" width="{SW}" height="{SH}"/>
  {HIDE_AMBIENT}
  <Complication type="RANGED_VALUE">
    <PartDraw x="0" y="0" width="{SW}" height="{SH}" name="phone_arc">
      <Arc centerX="{CX}" centerY="{CY}" width="364" height="364" startAngle="160" endAngle="160">
        <Transform target="startAngle" value="160 - 140 * clamp(([COMPLICATION.RANGED_VALUE_VALUE] - [COMPLICATION.RANGED_VALUE_MIN]) / clamp([COMPLICATION.RANGED_VALUE_MAX] - [COMPLICATION.RANGED_VALUE_MIN], 1, 1000000), 0, 1)"/>
        <Stroke color="{ACC_B}" thickness="7" cap="ROUND"/>
      </Arc>
    </PartDraw>
    {phone_label}
    {value_text(-14, 254, 100, 46, 'round(100 * ([COMPLICATION.RANGED_VALUE_VALUE] - [COMPLICATION.RANGED_VALUE_MIN]) / clamp([COMPLICATION.RANGED_VALUE_MAX] - [COMPLICATION.RANGED_VALUE_MIN], 1, 1000000))', '%s%%', 38, WHITE, name='phone_pct')}
  </Complication>
  <Complication type="SHORT_TEXT">
    {phone_label}
    {value_text(-14, 254, 100, 46, '[COMPLICATION.TEXT]', '%s', 38, WHITE, name='phone_txt')}
  </Complication>
  <Complication type="EMPTY">
    {phone_label}
    {label(-14, 254, 100, 46, '+', 38, ACC_B, font='rajdhani_bold', name='phone_empty')}
  </Complication>
</ComplicationSlot>'''

theme_opts = '\n      '.join(
    f'<ColorOption id="{tid}" displayName="@string/theme_{tid}" colors="{' '.join(cols)}"/>' for tid, _, cols in THEMES)

EX, EY = EYE_CX - EYE_W // 2, EYE_CY - EYE_H // 2 + 4
def eye_img(res):
    return f'''<Group x="0" y="0" width="450" height="450" name="{res}_g">
        <PartImage x="{EX}" y="{EY}" width="{EYE_W}" height="{EYE_H}" name="{res}">{HIDE_AMBIENT}<Image resource="{res}"/></PartImage>
      </Group>'''
RAIN = ' || '.join(f'[WEATHER.CONDITION] == {n}' for n in (4, 5, 6, 7, 9, 10, 11, 12))
CLOUD = ' || '.join(f'[WEATHER.CONDITION] == {n}' for n in (2, 3, 13, 14))
eye = f'''<Condition>
      <Expressions>
        <Expression name="rain"><![CDATA[[WEATHER.IS_AVAILABLE] && ({RAIN})]]></Expression>
        <Expression name="cloud"><![CDATA[[WEATHER.IS_AVAILABLE] && ({CLOUD})]]></Expression>
      </Expressions>
      <Compare expression="rain">{eye_img('eye_closed')}</Compare>
      <Compare expression="cloud">{eye_img('eye_half')}</Compare>
      <Default>{eye_img('eye_open')}</Default>
    </Condition>'''

watchface = f'''<?xml version="1.0" encoding="utf-8"?>
<WatchFace width="450" height="450" clipShape="CIRCLE">
  <Metadata key="CLOCK_TYPE" value="DIGITAL"/>
  <Metadata key="PREVIEW_TIME" value="16:02:00"/>
  <UserConfigurations>
    <ColorConfiguration id="theme" displayName="@string/cfg_theme" defaultValue="{THEMES[0][0]}">
      {theme_opts}
    </ColorConfiguration>
    <ListConfiguration id="world_city" displayName="@string/cfg_city" defaultValue="sao_paulo">
      {city_list_cfg}
    </ListConfiguration>
  </UserConfigurations>
  <Scene backgroundColor="#FF000000">
    <PartImage x="0" y="0" width="450" height="450" name="bg_base">
      {HIDE_AMBIENT}
      <Image resource="bg_base"/>
    </PartImage>
    <PartImage x="0" y="0" width="450" height="450" name="bg_tint" tintColor="{DECO}">
      {HIDE_AMBIENT}
      <Image resource="bg_tint"/>
    </PartImage>

    <!-- Dragon eye: open (clear), half closed (clouds/fog), closed (rain/snow/storm) -->
    {eye}

    <!-- Watch battery arc (left) -->
    <PartDraw x="0" y="0" width="450" height="450" name="watch_arc">
      {HIDE_AMBIENT}
      <Arc centerX="225" centerY="225" width="364" height="364" startAngle="200" endAngle="200">
        <Transform target="endAngle" value="200 + 140 * clamp([BATTERY_PERCENT], 0, 100) / 100"/>
        <Stroke color="{ACC_A}" thickness="7" cap="ROUND"/>
      </Arc>
    </PartDraw>
    {label(68, 274, 84, 24, 'WATCH', 18, ACC_A, name='watch_label', alpha=230)}
    {value_text(60, 294, 100, 46, '[BATTERY_PERCENT]', '%s%%', 38, WHITE, name='watch_pct')}

    <!-- Date (follows the watch language) -->
    <PartText x="55" y="96" width="340" height="38" name="date" alpha="230">
      <Text align="CENTER"><Font family="rajdhani_semibold" size="28" color="{PRIMARY}"><Upper><Template>%s %s %s<Parameter expression="[DAY_OF_WEEK_S]"/><Parameter expression="[DAY]"/><Parameter expression="[MONTH_S]"/></Template></Upper></Font></Text>
    </PartText>

    <!-- Main time -->
    <DigitalClock x="0" y="128" width="450" height="118">
      <TimeText format="hh:mm" hourFormat="SYNC_TO_DEVICE" align="CENTER" x="0" y="0" width="450" height="118">
        <Font family="orbitron_bold" size="90" color="{PRIMARY}"/>
      </TimeText>
    </DigitalClock>

    <!-- World clock (choose city in Customize) -->
    <ListConfiguration id="world_city">
      {''.join(city_options)}
    </ListConfiguration>

    <!-- Temperature -->
    {label(140, 330, 170, 24, 'TEMP', 18, PRIMARY, name='temp_label', alpha=180)}
    {temp}

    {phone}
  </Scene>
</WatchFace>
'''

strings = ['<?xml version="1.0" encoding="utf-8"?>', '<resources>',
           '  <string name="app_name">Draconater</string>',
           '  <string name="cfg_city">Fuso horário secundário</string>',
           '  <string name="slot_phone">Bateria do telemóvel</string>',
           '  <string name="cfg_theme">Cores</string>']
strings += [f'  <string name="theme_{tid}">{escape(n)}</string>' for tid, n, _ in THEMES]
strings += [f'  <string name="city_{cid}">{escape(lbl)}</string>' for cid, _, _, lbl in CITIES]
strings += ['</resources>', '']

PACKAGE = os.environ.get('PACKAGE_NAME', 'com.example.draconater.watchface')
PUBLISHER = os.environ.get('PUBLISHER', 'Draconater')
manifest = f'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="{PACKAGE}"
    android:versionCode="5"
    android:versionName="2.3">
    <uses-sdk android:minSdkVersion="34" android:targetSdkVersion="34"/>
    <uses-feature android:name="android.hardware.type.watch"/>
    <application android:hasCode="false" android:label="@string/app_name">
        <property android:name="com.google.wear.watchface.format.version" android:value="2"/>
        <property android:name="com.google.wear.watchface.format.publisher" android:value="{PUBLISHER}"/>
    </application>
</manifest>
'''

info = '''<?xml version="1.0" encoding="utf-8"?>
<WatchFaceInfo>
    <Preview value="@drawable/preview"/>
    <MultipleInstancesAllowed value="true"/>
    <Editable value="true"/>
</WatchFaceInfo>
'''

open(f'{P}/res/raw/watchface.xml', 'w').write(watchface)
open(f'{P}/res/values/strings.xml', 'w').write('\n'.join(strings))
open(f'{P}/AndroidManifest.xml', 'w').write(manifest)
open(f'{P}/res/xml/watch_face_info.xml', 'w').write(info)
print('ok')
