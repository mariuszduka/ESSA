'''
ESSA :: Electronic Grade Book Assistant
Copyright (C) 2025, 2026 Mariusz Duka
This file is part of ESSA and is licensed under the GNU GPLv3 or later.
See the LICENSE file for full text.
'''

import re
import threading
import queue

import tkinter as tk
import ttkbootstrap as ttk


class MfaDialog:
    '''E-Klase MFA (SMS code) input dialog, styled like the rest of ESSA.

    Built from ttkbootstrap widgets and the application font. The caller
    creates it on the Tkinter (main) thread and calls wait_for_code(), which
    shows the dialog and blocks until it is closed.

    Returns:
        the entered code (str) when the user confirms (Enter or the
        confirmation button), or None when the dialog is cancelled (Escape or
        the window close button).

    The submission function is shared by the Enter binding and the confirm
    button, and a guard prevents double submission.
    '''

    def __init__(self, parent, font_name='Arial'):
        self.result = None
        self._closed = False

        self.top = ttk.Toplevel(master=parent)
        self.top.title('E-Klase MFA')
        self.top.attributes('-toolwindow', 1)
        self.top.attributes('-topmost', 1)
        self.top.resizable(False, False)
        self.top.transient(parent)
        self.top.protocol('WM_DELETE_WINDOW', self.cancel)

        # center over the main window (same math as App.message_box)
        window_width = 400
        window_height = 160
        parent.update_idletasks()
        center_x = parent.winfo_rootx() + int((parent.winfo_width() - window_width) / 2)
        center_y = parent.winfo_rooty() + int((parent.winfo_height() - window_height) / 2)
        self.top.geometry(f'{window_width}x{window_height}+{center_x}+{center_y}')

        body = ttk.Frame(self.top, padding=(20, 20, 20, 10))
        body.pack(fill='both', expand=True)

        label = ttk.Label(
            body,
            text='Ievadi SMS autentifikācijas kodu:',
            font=(font_name, 10, 'normal')
        )
        label.pack(fill='x', anchor='w', pady=(0, 10))

        self.code_entry = ttk.Entry(body, width=24, font=(font_name, 11, 'normal'))
        self.code_entry.pack(fill='x', pady=(0, 10))

        buttons = ttk.Frame(body)
        buttons.pack(fill='x')

        confirm_button = ttk.Button(
            buttons,
            text='Apstiprināt',
            bootstyle='primary',
            width=12,
            command=self.submit
        )
        confirm_button.pack(side='right', padx=(5, 0))

        cancel_button = ttk.Button(buttons, text='Atcelt', width=12, command=self.cancel)
        cancel_button.pack(side='right')

        # keyboard handling: Enter submits (same function as the button),
        # Escape cancels
        self.code_entry.bind('<Return>', self.submit)
        self.code_entry.bind('<KP_Enter>', self.submit)
        self.top.bind('<Return>', self.submit)
        self.top.bind('<KP_Enter>', self.submit)
        self.top.bind('<Escape>', self.cancel)

    def submit(self, event=None):
        '''Submit the entered code (shared by Enter and the confirm button).'''
        if self._closed:
            return 'break'

        code = self.code_entry.get().strip()
        if not code:
            # never submit an empty code; keep the dialog open
            return 'break'

        self._closed = True
        self.result = code
        self.top.destroy()
        return 'break'

    def cancel(self, event=None):
        '''Cancel the dialog (shared by Escape and the window close button).'''
        if self._closed:
            return 'break'

        self._closed = True
        self.result = None
        self.top.destroy()
        return 'break'

    def wait_for_code(self):
        '''Show the dialog and block until it is closed; return the result.'''
        self.top.wait_visibility()
        self.code_entry.focus_set()

        try:
            self.top.wait_window()
        except tk.TclError:
            # the main window was destroyed while the dialog was open
            self.result = None

        return self.result


class EKlaseAuth(ttk.Frame):
    def __init__(self, parent, controller, platform): 
        ttk.Frame.__init__(self, parent, width=controller.view_width, height=controller.view_height)

        self.lock = False

        self.platform = platform
        self.controller = controller

        # MFA callback
        self.platform.mfa_code_provider = self.request_mfa_code

        # Communication with authentication worker
        self._ui_queue = queue.Queue()

        # Process worker requests in Tkinter main thread
        self.winfo_toplevel().after(100, self.process_ui_queue)

        self.login = ttk.StringVar()
        self.password = ttk.StringVar()

        # TOP FRAME
        self.main_frame = ttk.Frame(self)
        self.controller.top_menu_buttons(self.main_frame)

        # LEFT FRAME LOGIN
        self.left_frame = ttk.Frame(self)
        self.left_frame.pack(side='left', fill='none', padx=10, pady=(0,110), expand=True)

        label = ttk.Label(self.left_frame, text='AUTORIZĒTIES AR E-KLASE', justify='center', font=(controller.default_font_name, 11, 'bold'))
        label.pack(pady=(40,20), expand=True)

        # user name
        login_label = ttk.Label(self.left_frame, text='Lietotājvārds:')
        login_label.pack(fill='x', expand=True)

        login_entry = ttk.Entry(self.left_frame, textvariable=self.login, font=(controller.default_font_name, 11, 'normal'))
        login_entry.pack(fill='x', expand=True, pady=(0,10))
        login_entry.bind('<Return>', self.auth_login)
        login_entry.focus()

        # password
        password_label = ttk.Label(self.left_frame, text='Parole:')
        password_label.pack(fill='x', expand=True)

        password_entry = ttk.Entry(self.left_frame, textvariable=self.password, show='*', font=(controller.default_font_name, 11, 'normal'))
        password_entry.pack(fill='x', expand=True, pady=(0,10))
        password_entry.bind('<Return>', self.auth_login)

        # auth button
        self.login_button = ttk.Button(self.left_frame, text='Autorizācija', command=self.auth_login)
        self.login_button.pack(fill='x', expand=True, pady=(10,20))

        # LEFT FRAME LOGOUT
        self.left_frame_logout = ttk.Frame(self)
        self.left_frame_logout.pack(side='left', fill='none', padx=10, pady=(0,110), expand=True)

        label = ttk.Label(self.left_frame_logout, text='AUTORIZĒTIES AR E-KLASE', justify='center', font=(controller.default_font_name, 11, 'bold'))
        label.pack(pady=(0,20), expand=True)

        # auth button
        self.logout_button = ttk.Button(self.left_frame_logout, text='Izlogoties', command=self.auth_logout)
        self.logout_button.pack(fill='x', expand=True, pady=(20,75))

        # RIGHT FRAME
        right_frame = ttk.Frame(self)
        right_frame.pack(side='right', fill='none', padx=(10,140), pady=(10,90), expand=False)

        text_info = '''Lai izgūtu datus no elektroniskās skolvadības sistēmas, nepieciešama autorizēta darbinieka piekļuve. '''
        text_info += '''Pieejamo datu apjoms ir atkarīgs no E-klasē piešķirtajām tiesībām.\n'''
        text_info += '''Drošības nolūkos lietotājvārds un parole netiek saglabāti datorā. '''
        text_info += '''Lejupielādētie dati tiek glabāti lokālajās datubāzēs, kuras var būt šifrētas. '''
        text_info += '''Lai analīzes rezultāti būtu aktuāli, regulāri atjauno datus no E-klases. '''
        text_info += '''Pirms datu izgūšanas pārliecinies, ka esi izvēlējies nepieciešamās klases un datu veidus. '''
        text_info += '''\nAtceries! Nedalies ar saviem E-klases piekļuves datiem. '''
        text_info += '''Ja nevari pieslēgties, pārbaudi, vai ievadītie dati ir pareizi un vai izmanto jaunāko programmas versiju. '''
         
        text_box = ttk.Text(right_frame, width=48, height=10, wrap='word', spacing1=10)
        text_box.pack()
        text_box.insert(tk.END, 'INFORMĀCIJA\n', ('important'))
        text_box.tag_configure('important', foreground='#eb6234', justify='center', font=(controller.default_font_name, 11, 'bold'))
        text_box.insert(tk.END, text_info)

        text_box.config(state='disabled', cursor='arrow', highlightthickness=0, borderwidth=0, takefocus=False)  # Make the Text widget read-only, disable text selection, set background, and remove border
        text_box.bind("<1>", lambda e: "break")  # Disable text selection by blocking mouse clicks

        self.before()
    
    def before(self):
        self.left_frame.pack_forget()
        self.left_frame_logout.pack_forget()

        if self.platform.is_authenticated:
            self.left_frame_logout.pack(side='left', fill='none', padx=10, pady=(10,90), expand=True)
        else:
            self.left_frame.pack(side='left', fill='none', padx=10, pady=(10,130), expand=True)
        
    def on_after_show(self):
        return None

    def is_locked(self):
        return self.lock

    def lock_frame(self):
        self.lock = True        
        self.login_button.config(state='disabled')
        self.controller.update_menu_states(tk.DISABLED)

    def unlock_frame(self):
        self.lock = False        
        self.login_button.config(state='normal')
        self.controller.update_menu_states(tk.NORMAL)

    def request_mfa_code(self):
        event = threading.Event()
        result = {'code': None}

        self._ui_queue.put(('mfa', event, result))

        # Wait for user input
        event.wait()

        return result['code']


    def process_ui_queue(self):
        try:
            while True:
                item = self._ui_queue.get_nowait()

                if item[0] == 'mfa':
                    _, event, result = item

                    try:
                        result['code'] = MfaDialog(
                            self.winfo_toplevel(),
                            font_name=self.controller.default_font_name
                        ).wait_for_code()
                    finally:
                        event.set()

                elif item[0] == 'login_done':
                    _, success, error_msg = item
                    self.auth_login_finished(success, error_msg)

        except queue.Empty:
            pass

        self.winfo_toplevel().after(100, self.process_ui_queue)

    def auth_login(self, event=None):

        if self.lock:
            return False

        login = self.login.get().strip()
        password = self.password.get().strip()

        auth_error_msg = 'Nepareizi ievadīts lietotājvārds un/vai parole.'

        personal_code_pattern = r'\d{6}-\d{5}'
        username_pattern = r'[A-Za-z0-9_.@-]{3,}'

        is_personal_code = re.fullmatch(personal_code_pattern, login) is not None
        is_username = re.fullmatch(username_pattern, login) is not None

        if not (login and password and (is_personal_code or is_username)):
            self.controller.message_box(
                title='Autorizācijas kļūda',
                message=auth_error_msg
            )
            return False

        self.platform.set_login(login)
        self.platform.set_password(password)

        self.lock_frame()

        threading.Thread(
            target=self.auth_login_worker,
            daemon=True
        ).start()

        return True

    def auth_login_worker(self):

        success = False
        error_msg = 'Nepareizi ievadīts lietotājvārds un/vai parole.'

        try:
            # Connect.auth_login() handles:
            # - username/password authentication
            # - MFA
            # - school ID
            # - user permissions

            if self.platform.auth_login(False):

                if self.platform.req_classes_idx(json_save=False):
                    success = True
                else:
                    error_msg = 'Nav pieejas klases datiem.'

            else:
                error_messages = {
                    'SMS authentication process was cancelled.':
                        'SMS autentifikācijas process tika atcelts.',

                    'Invalid SMS authentication code format.':
                        'Nepareizs SMS autentifikācijas koda formāts.',

                    'Incorrect SMS authentication code.':
                        'Nepareizs SMS autentifikācijas kods.'
                }

                error_msg = error_messages.get(
                    self.platform.auth_error,
                    'Nepareizi ievadīts lietotājvārds un/vai parole.'
                )

        except Exception as e:
            print('[!] E-Klase => Authentication error:', e)

        self._ui_queue.put(('login_done', success, error_msg))

    def auth_login_finished(self, success, error_msg):

        self.unlock_frame()

        if success:
            self.login.set('')
            self.password.set('')

            self.controller.show_frame_name('EKlaseGetData')
            return True

        self.platform.set_login('')
        self.platform.set_password('')
        self.platform.set_user_name('')

        self.controller.message_box(
            title='Autorizācijas kļūda',
            message=error_msg
        )

        return False

    def auth_logout(self):
        self.platform.auth_logout()
        self.left_frame_logout.pack_forget()        
        self.left_frame.pack(side='left', fill='none', padx=10, pady=(10,130), expand=True)
        self.controller.bottom_bar()