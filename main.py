"""
EMEMZYVISUALS - iPhone Calculator
Clean Design WITHOUT Battery Display
Professional iPhone-like Calculator
"""

import os
import math
import re
from datetime import datetime
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.togglebutton import ToggleButton
from kivy.core.window import Window
from kivy.animation import Animation
from kivy.graphics import Color, RoundedRectangle, Rectangle
from kivy.properties import StringProperty, NumericProperty, ListProperty
from kivy.clock import Clock
from kivy.uix.behaviors import ButtonBehavior

# Set window size for desktop
Window.size = (400, 700)
Window.clearcolor = (0.05, 0.05, 0.05, 1)  # Dark theme

class CalcButton(ButtonBehavior, Label):
    """Custom button with iPhone-like design"""
    bg_color = ListProperty([0.2, 0.2, 0.2, 1])
    text_color = ListProperty([1, 1, 1, 1])
    font_size = NumericProperty(24)
    radius = ListProperty([20])
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.halign = 'center'
        self.valign = 'middle'
        self.bind(size=self._update_canvas)
        self.bind(pos=self._update_canvas)
        
    def _update_canvas(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self.bg_color)
            RoundedRectangle(pos=self.pos, size=self.size, radius=self.radius)
    
    def on_press(self):
        anim = Animation(bg_color=[c * 0.7 for c in self.bg_color[:3]] + [1], duration=0.1)
        anim.start(self)
    
    def on_release(self):
        anim = Animation(bg_color=self.bg_color, duration=0.1)
        anim.start(self)

class iPhoneCalculator(App):
    display_text = StringProperty('0')
    history_text = StringProperty('')
    
    # Status bar properties
    time_text = StringProperty('')
    date_text = StringProperty('')
    network_icon = StringProperty('📶')
    
    # Calculator properties
    is_scientific = False
    deg_rad_mode = 'DEG'
    current_input = '0'
    expression = ''
    last_result = ''
    
    def build(self):
        # Main layout with iPhone-like styling
        self.main_layout = BoxLayout(orientation='vertical', spacing=0)
        
        # ============================
        # CLEAN IPHONE STATUS BAR (NO BATTERY)
        # ============================
        status_bar = BoxLayout(orientation='vertical', size_hint=(1, 0.1), spacing=0, padding=[10, 0])
        
        with status_bar.canvas.before:
            Color(0, 0, 0, 0.8)  # Semi-transparent black
            Rectangle(pos=status_bar.pos, size=status_bar.size)
        
        # Time row (centered)
        time_row = BoxLayout(size_hint=(1, 0.6))
        
        # Current time label
        self.time_label = Label(
            text='',
            font_size='18sp',
            color=[1, 1, 1, 1],
            bold=True,
            halign='center'
        )
        self.time_label.bind(size=self.time_label.setter('text_size'))
        
        time_row.add_widget(Label())  # Left spacer
        time_row.add_widget(self.time_label)
        time_row.add_widget(Label())  # Right spacer
        
        # Info row: Network and Date only
        info_row = BoxLayout(size_hint=(1, 0.4), spacing=5)
        
        # Network icon on left
        self.network_label = Label(
            text=self.network_icon,
            font_size='12sp',
            color=[0.9, 0.9, 0.9, 1]
        )
        
        # Current date in center
        self.date_label = Label(
            text='',
            font_size='12sp',
            color=[0.8, 0.8, 0.8, 1],
            halign='center'
        )
        self.date_label.bind(size=self.date_label.setter('text_size'))
        
        # Right side empty (no battery)
        right_spacer = Label()
        
        info_row.add_widget(self.network_label)
        info_row.add_widget(self.date_label)
        info_row.add_widget(right_spacer)
        
        status_bar.add_widget(time_row)
        status_bar.add_widget(info_row)
        
        # ============================
        # HEADER WITH EMEMZYVISUALS
        # ============================
        header = BoxLayout(orientation='vertical', size_hint=(1, 0.12), padding=[20, 5])
        
        watermark = Label(
            text='EMEMZYVISUALS CALCULATOR',
            font_size='16sp',
            color=[0.6, 0.8, 1, 1],
            bold=True
        )
        
        self.mode_label = Label(
            text='STANDARD',
            font_size='13sp',
            color=[0.7, 0.7, 0.7, 1]
        )
        
        header.add_widget(watermark)
        header.add_widget(self.mode_label)
        
        # ============================
        # CALCULATOR DISPLAY
        # ============================
        display_area = BoxLayout(orientation='vertical', size_hint=(1, 0.25), padding=[20, 0])
        
        # History display
        self.history_display = Label(
            text=self.history_text,
            font_size='20sp',
            color=[0.6, 0.6, 0.6, 1],
            halign='right',
            size_hint=(1, 0.4)
        )
        self.history_display.bind(size=self.history_display.setter('text_size'))
        
        # Main display
        self.main_display = Label(
            text=self.display_text,
            font_size='52sp',
            color=[1, 1, 1, 1],
            halign='right',
            size_hint=(1, 0.6)
        )
        self.main_display.bind(size=self.main_display.setter('text_size'))
        
        display_area.add_widget(self.history_display)
        display_area.add_widget(self.main_display)
        
        # ============================
        # MODE TOGGLE
        # ============================
        mode_toggle = BoxLayout(size_hint=(1, 0.06), spacing=2, padding=[2, 0, 2, 2])
        
        self.normal_btn = ToggleButton(
            text='STANDARD',
            group='mode',
            state='down',
            background_color=[0.3, 0.3, 0.3, 1],
            color=[1, 1, 1, 1],
            font_size='12sp'
        )
        self.normal_btn.bind(on_press=self.switch_to_normal)
        
        self.sci_btn = ToggleButton(
            text='SCIENTIFIC',
            group='mode',
            background_color=[0.3, 0.3, 0.3, 1],
            color=[1, 1, 1, 1],
            font_size='12sp'
        )
        self.sci_btn.bind(on_press=self.switch_to_scientific)
        
        mode_toggle.add_widget(self.normal_btn)
        mode_toggle.add_widget(self.sci_btn)
        
        # ============================
        # BUTTONS GRID
        # ============================
        self.buttons_grid = GridLayout(cols=4, spacing=2, padding=2, size_hint=(1, 0.47))
        
        # Build initial calculator
        self.build_standard_calculator()
        
        # ============================
        # ASSEMBLE EVERYTHING
        # ============================
        self.main_layout.add_widget(status_bar)
        self.main_layout.add_widget(header)
        self.main_layout.add_widget(display_area)
        self.main_layout.add_widget(mode_toggle)
        self.main_layout.add_widget(self.buttons_grid)
        
        # START REAL-TIME UPDATES
        # Update immediately
        self.update_real_time()
        # Update every second for smooth time display
        Clock.schedule_interval(lambda dt: self.update_real_time(), 1)
        
        return self.main_layout
    
    def update_real_time(self):
        """Update all real-time elements with correct local time"""
        try:
            # Get current local time
            now = datetime.now()
            
            # ============================
            # UPDATE TIME
            # ============================
            # Format: 9:41 AM (iPhone style without leading zero)
            current_time = now.strftime('%I:%M %p')
            
            # Remove leading zero from hour (iPhone doesn't show "09:41")
            if current_time.startswith('0'):
                current_time = current_time[1:]
            
            # Update time label
            self.time_label.text = current_time
            self.time_text = current_time
            
            # ============================
            # UPDATE DATE
            # ============================
            # Format: Tue, Mar 19 (iPhone style)
            current_date = now.strftime('%a, %b %d')
            
            # Update date label
            self.date_label.text = current_date
            self.date_text = current_date
            
            # ============================
            # UPDATE NETWORK ICON
            # ============================
            # Rotate through network icons based on seconds
            icons = ['📶', '📡', '📶', '📡']
            icon_idx = now.second % len(icons)
            self.network_label.text = icons[icon_idx]
            self.network_icon = icons[icon_idx]
            
        except Exception as e:
            # Fallback if something goes wrong
            self.time_label.text = now.strftime('%H:%M')
            self.date_label.text = now.strftime('%m/%d')
    
    def build_standard_calculator(self):
        """Build standard iPhone-like calculator"""
        self.buttons_grid.clear_widgets()
        self.buttons_grid.cols = 4
        self.is_scientific = False
        self.mode_label.text = 'STANDARD'
        
        buttons = [
            # Row 1
            {'text': 'AC', 'bg': [0.6, 0.6, 0.6, 1], 'txt': [0, 0, 0, 1], 'cmd': 'clear_all'},
            {'text': '±', 'bg': [0.6, 0.6, 0.6, 1], 'txt': [0, 0, 0, 1], 'cmd': 'negate'},
            {'text': '%', 'bg': [0.6, 0.6, 0.6, 1], 'txt': [0, 0, 0, 1], 'cmd': 'percent'},
            {'text': '÷', 'bg': [1, 0.6, 0, 1], 'txt': [1, 1, 1, 1], 'cmd': 'operator'},
            
            # Row 2
            {'text': '7', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '8', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '9', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '×', 'bg': [1, 0.6, 0, 1], 'txt': [1, 1, 1, 1], 'cmd': 'operator'},
            
            # Row 3
            {'text': '4', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '5', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '6', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '−', 'bg': [1, 0.6, 0, 1], 'txt': [1, 1, 1, 1], 'cmd': 'operator'},
            
            # Row 4
            {'text': '1', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '2', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '3', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '+', 'bg': [1, 0.6, 0, 1], 'txt': [1, 1, 1, 1], 'cmd': 'operator'},
            
            # Row 5
            {'text': '0', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number', 'col': 2},
            {'text': '.', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'decimal'},
            {'text': '=', 'bg': [1, 0.6, 0, 1], 'txt': [1, 1, 1, 1], 'cmd': 'equals'},
        ]
        
        for btn_config in buttons:
            col_span = btn_config.get('col', 1)
            
            if col_span > 1:
                container = BoxLayout(spacing=2)
                btn = self.create_button(btn_config)
                container.add_widget(btn)
                
                for _ in range(col_span - 1):
                    empty = Label()
                    container.add_widget(empty)
                
                self.buttons_grid.add_widget(container)
            else:
                btn = self.create_button(btn_config)
                self.buttons_grid.add_widget(btn)
    
    def build_scientific_calculator(self):
        """Build scientific calculator"""
        self.buttons_grid.clear_widgets()
        self.buttons_grid.cols = 5
        self.is_scientific = True
        self.mode_label.text = 'SCIENTIFIC'
        
        buttons = [
            {'text': '(', 'bg': [0.4, 0.4, 0.6, 1], 'txt': [1, 1, 1, 1], 'cmd': 'parenthesis'},
            {'text': ')', 'bg': [0.4, 0.4, 0.6, 1], 'txt': [1, 1, 1, 1], 'cmd': 'parenthesis'},
            {'text': 'sin', 'bg': [0.3, 0.5, 0.7, 1], 'txt': [1, 1, 1, 1], 'cmd': 'function'},
            {'text': 'cos', 'bg': [0.3, 0.5, 0.7, 1], 'txt': [1, 1, 1, 1], 'cmd': 'function'},
            {'text': 'tan', 'bg': [0.3, 0.5, 0.7, 1], 'txt': [1, 1, 1, 1], 'cmd': 'function'},
            {'text': 'π', 'bg': [0.5, 0.3, 0.7, 1], 'txt': [1, 1, 1, 1], 'cmd': 'constant'},
            {'text': 'e', 'bg': [0.5, 0.3, 0.7, 1], 'txt': [1, 1, 1, 1], 'cmd': 'constant'},
            {'text': '√', 'bg': [0.3, 0.5, 0.7, 1], 'txt': [1, 1, 1, 1], 'cmd': 'function'},
            {'text': 'x²', 'bg': [0.3, 0.5, 0.7, 1], 'txt': [1, 1, 1, 1], 'cmd': 'function'},
            {'text': 'x!', 'bg': [0.3, 0.5, 0.7, 1], 'txt': [1, 1, 1, 1], 'cmd': 'function'},
            {'text': 'AC', 'bg': [0.6, 0.6, 0.6, 1], 'txt': [0, 0, 0, 1], 'cmd': 'clear_all'},
            {'text': '±', 'bg': [0.6, 0.6, 0.6, 1], 'txt': [0, 0, 0, 1], 'cmd': 'negate'},
            {'text': '%', 'bg': [0.6, 0.6, 0.6, 1], 'txt': [0, 0, 0, 1], 'cmd': 'percent'},
            {'text': '÷', 'bg': [1, 0.6, 0, 1], 'txt': [1, 1, 1, 1], 'cmd': 'operator'},
            {'text': 'log', 'bg': [0.3, 0.5, 0.7, 1], 'txt': [1, 1, 1, 1], 'cmd': 'function'},
            {'text': '7', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '8', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '9', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '×', 'bg': [1, 0.6, 0, 1], 'txt': [1, 1, 1, 1], 'cmd': 'operator'},
            {'text': 'ln', 'bg': [0.3, 0.5, 0.7, 1], 'txt': [1, 1, 1, 1], 'cmd': 'function'},
            {'text': '4', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '5', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '6', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '−', 'bg': [1, 0.6, 0, 1], 'txt': [1, 1, 1, 1], 'cmd': 'operator'},
            {'text': 'D/R', 'bg': [0.5, 0.3, 0.5, 1], 'txt': [1, 1, 1, 1], 'cmd': 'toggle_mode'},
            {'text': '1', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '2', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '3', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number'},
            {'text': '+', 'bg': [1, 0.6, 0, 1], 'txt': [1, 1, 1, 1], 'cmd': 'operator'},
            {'text': '10ˣ', 'bg': [0.3, 0.5, 0.7, 1], 'txt': [1, 1, 1, 1], 'cmd': 'function'},
            {'text': '0', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'number', 'col': 2},
            {'text': '.', 'bg': [0.2, 0.2, 0.2, 1], 'txt': [1, 1, 1, 1], 'cmd': 'decimal'},
            {'text': '=', 'bg': [1, 0.6, 0, 1], 'txt': [1, 1, 1, 1], 'cmd': 'equals'},
            {'text': 'eˣ', 'bg': [0.3, 0.5, 0.7, 1], 'txt': [1, 1, 1, 1], 'cmd': 'function'},
        ]
        
        for btn_config in buttons:
            col_span = btn_config.get('col', 1)
            if col_span > 1:
                container = BoxLayout(spacing=2)
                btn = self.create_button(btn_config)
                container.add_widget(btn)
                for _ in range(col_span - 1):
                    empty = Label()
                    container.add_widget(empty)
                self.buttons_grid.add_widget(container)
            else:
                btn = self.create_button(btn_config)
                self.buttons_grid.add_widget(btn)
    
    def create_button(self, config):
        btn = CalcButton(
            text=config['text'],
            bg_color=config['bg'],
            color=config['txt'],
            font_size='22sp'
        )
        if config['cmd'] == 'number':
            btn.bind(on_press=lambda instance: self.add_number(instance.text))
        elif config['cmd'] == 'operator':
            btn.bind(on_press=lambda instance: self.add_operator(instance.text))
        elif config['cmd'] == 'function':
            btn.bind(on_press=lambda instance: self.add_function(instance.text))
        elif config['cmd'] == 'clear_all':
            btn.bind(on_press=lambda instance: self.clear_all())
        elif config['cmd'] == 'negate':
            btn.bind(on_press=lambda instance: self.negate())
        elif config['cmd'] == 'percent':
            btn.bind(on_press=lambda instance: self.percent())
        elif config['cmd'] == 'decimal':
            btn.bind(on_press=lambda instance: self.add_decimal())
        elif config['cmd'] == 'equals':
            btn.bind(on_press=lambda instance: self.calculate())
        elif config['cmd'] == 'constant':
            btn.bind(on_press=lambda instance: self.add_constant(instance.text))
        elif config['cmd'] == 'parenthesis':
            btn.bind(on_press=lambda instance: self.add_parenthesis(instance.text))
        elif config['cmd'] == 'toggle_mode':
            btn.bind(on_press=lambda instance: self.toggle_deg_rad())
        return btn
    
    def switch_to_normal(self, instance=None):
        self.normal_btn.state = 'down'
        self.sci_btn.state = 'normal'
        self.build_standard_calculator()
    
    def switch_to_scientific(self, instance=None):
        self.normal_btn.state = 'normal'
        self.sci_btn.state = 'down'
        self.build_scientific_calculator()
    
    def add_number(self, num):
        if self.display_text == '0' or self.last_result:
            self.current_input = num
            self.last_result = ''
        else:
            self.current_input += num
        self.update_display()
    
    def add_decimal(self):
        if '.' not in self.current_input:
            if not self.current_input or self.last_result:
                self.current_input = '0.'
            else:
                self.current_input += '.'
            self.update_display()
    
    def negate(self):
        if self.current_input and self.current_input != '0':
            if self.current_input[0] == '-':
                self.current_input = self.current_input[1:]
            else:
                self.current_input = '-' + self.current_input
            self.update_display()
    
    def percent(self):
        try:
            value = float(self.current_input) / 100
            self.current_input = str(value)
            self.update_display()
        except:
            pass
    
    def add_operator(self, op):
        if self.expression and self.expression[-1] in '+-×÷':
            self.expression = self.expression[:-1] + op
        else:
            if self.last_result:
                self.expression = self.last_result + op
                self.last_result = ''
            else:
                self.expression = self.current_input + op
        self.history_text = self.expression
        self.current_input = '0'
        self.update_display()
    
    def add_function(self, func):
        try:
            if func == 'sin':
                result = math.sin(math.radians(float(self.current_input)) if self.deg_rad_mode == 'DEG' else float(self.current_input))
            elif func == 'cos':
                result = math.cos(math.radians(float(self.current_input)) if self.deg_rad_mode == 'DEG' else float(self.current_input))
            elif func == 'tan':
                result = math.tan(math.radians(float(self.current_input)) if self.deg_rad_mode == 'DEG' else float(self.current_input))
            elif func == '√':
                result = math.sqrt(float(self.current_input))
            elif func == 'x²':
                result = float(self.current_input) ** 2
            elif func == 'x!':
                result = math.factorial(int(float(self.current_input)))
            elif func == 'log':
                result = math.log10(float(self.current_input))
            elif func == 'ln':
                result = math.log(float(self.current_input))
            elif func == '10ˣ':
                result = 10 ** float(self.current_input)
            elif func == 'eˣ':
                result = math.exp(float(self.current_input))
            else:
                return
            self.current_input = str(round(result, 10))
            self.update_display()
        except:
            self.display_text = 'Error'
            Clock.schedule_once(lambda dt: setattr(self, 'display_text', '0'), 1)
    
    def add_constant(self, const):
        if const == 'π':
            self.current_input = str(math.pi)
        elif const == 'e':
            self.current_input = str(math.e)
        self.update_display()
    
    def add_parenthesis(self, paren):
        self.current_input += paren
        self.update_display()
    
    def toggle_deg_rad(self):
        self.deg_rad_mode = 'RAD' if self.deg_rad_mode == 'DEG' else 'DEG'
        anim = Animation(color=[1, 1, 0, 1], duration=0.3) + Animation(color=[1, 1, 1, 1], duration=0.3)
        for child in self.buttons_grid.children:
            if hasattr(child, 'text') and child.text == 'D/R':
                anim.start(child)
                break
    
    def clear_all(self):
        self.current_input = '0'
        self.expression = ''
        self.history_text = ''
        self.last_result = ''
        self.update_display()
    
    def calculate(self):
        try:
            full_expr = self.expression + self.current_input
            full_expr = full_expr.replace('×', '*').replace('÷', '/').replace('−', '-')
            result = eval(full_expr, {"__builtins__": {}}, {"math": math})
            if isinstance(result, float):
                if result.is_integer():
                    result_str = str(int(result))
                else:
                    result_str = f"{result:.10f}".rstrip('0').rstrip('.')
            else:
                result_str = str(result)
            self.history_text = full_expr.replace('*', '×').replace('/', '÷') + ' ='
            self.current_input = result_str
            self.last_result = result_str
            self.expression = ''
            self.update_display()
        except Exception as e:
            self.display_text = 'Error'
            Clock.schedule_once(lambda dt: setattr(self, 'display_text', '0'), 1)
    
    def update_display(self):
        self.display_text = self.current_input
        self.main_display.text = self.display_text
        self.history_display.text = self.history_text
        anim = Animation(font_size=56, duration=0.1) + Animation(font_size=52, duration=0.1)
        anim.start(self.main_display)

if __name__ == '__main__':
    iPhoneCalculator().run()