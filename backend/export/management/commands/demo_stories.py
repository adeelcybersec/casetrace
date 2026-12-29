"""The words of the demonstration cases. Every person, place and event in them is invented.

One line of STORIES is one case:
category, title, what happened, items as (kind, make and model), what the examination found.
"""

STORIES = [
    (
        "FRAUD",
        "Supplier invoices paid twice",
        "Finance found eleven invoices of one supplier that were paid two times within three months. The second payment went to a different account.",
        [("Computer", "HP EliteDesk 800 G6"), ("Digital document", "Invoice set, 11 PDF files")],
        "The second set of invoices was edited on this computer. The account number is the only change.",
    ),
    (
        "FRAUD",
        "Changed bank details email",
        "An email in the name of a supplier asked the accounts team to use a new bank account. One payment was made before the supplier was called.",
        [("Laptop", "Dell Latitude 5420")],
        "The email came from a look-alike domain with one letter changed. The reply address did not belong to the supplier.",
    ),
    (
        "FRAUD",
        "Fake refund claims at the help desk",
        "Fourteen refunds were approved for students who never paid the fee.",
        [("Computer", "Lenovo ThinkCentre M70q"), ("USB storage", "Kingston DataTraveler 32 GB")],
        "A spreadsheet on the USB drive lists the same fourteen roll numbers and amounts.",
    ),
    (
        "FRAUD",
        "Fuel card used on closed days",
        "The transport office reported fuel card payments on eight public holidays.",
        [("Mobile device", "Xiaomi Redmi Note 12")],
        "Photos of the card and its PIN were sent from this phone two days before the first payment.",
    ),
    (
        "INTRUSION",
        "Staff mailbox opened from abroad",
        "The mail server recorded logins to a lecturer's mailbox at 03:12 from a country they have never visited.",
        [("Laptop", "HP ProBook 450 G8"), ("Network data", "Mail server login export")],
        "The password was typed into a copy of the login page six hours before the first foreign login.",
    ),
    (
        "INTRUSION",
        "Library web server break-in",
        "The library catalogue showed an unknown page for two hours. The server was taken offline and its disk was removed.",
        [("Hard drive", "Seagate Barracuda 2 TB"), ("Network data", "Firewall log export, 7 days")],
        "An upload form accepted a script file. The script was used to replace the first page.",
    ),
    (
        "INTRUSION",
        "VPN account used by a former employee",
        "The account of a person who had left two months earlier was used on four evenings.",
        [("Network data", "VPN log export, 30 days")],
        "All four sessions came from one home connection and opened the shared project folder.",
    ),
    (
        "INTRUSION",
        "Unknown device on the exam network",
        "A small wireless router was found behind a cabinet in the exam control room.",
        [("Other", "TP-Link TL-WR902AC router"), ("Memory card", "SanDisk microSD 32 GB")],
        "The router was set up nine days before it was found. Three devices had connected to it.",
    ),
    (
        "DATA_THEFT",
        "Customer list copied before resignation",
        "A sales officer resigned, and the customer list appeared at a competitor a week later.",
        [("Laptop", "Lenovo ThinkPad E14"), ("USB storage", "SanDisk Ultra 64 GB")],
        "The customer list was copied to this USB drive on the evening before the resignation letter.",
    ),
    (
        "DATA_THEFT",
        "Exam papers shared before the exam",
        "Photos of a final exam paper were sent to a class group nine hours before the exam.",
        [("Mobile device", "Samsung Galaxy A54"), ("Computer", "Dell OptiPlex 7090")],
        "The photos were taken with this phone in the print room. The place is stored in the picture files.",
    ),
    (
        "DATA_THEFT",
        "Salary file sent to a private address",
        "A file with the salaries of 212 employees left the company in an email attachment.",
        [("Computer", "HP ProDesk 400 G7")],
        "The file was opened, saved under a new name and attached to a private webmail within six minutes.",
    ),
    (
        "DATA_THEFT",
        "Research data missing after a lab visit",
        "A backup drive was not in its cabinet after a group of visitors left the laboratory. It was handed in the next day.",
        [("Hard drive", "WD My Passport 1 TB")],
        "The drive was connected to an unknown computer for 48 minutes while it was missing.",
    ),
    (
        "DATA_THEFT",
        "Source code on a public website",
        "Part of an internal program was found on a public code website.",
        [("Laptop", "Apple MacBook Air M1")],
        "The upload was made from this laptop with a private account. No password was in the uploaded part.",
    ),
    (
        "HARASSMENT",
        "Threatening messages to a student",
        "A student received 37 messages from an unknown number over five days and reported them to the student office.",
        [("Mobile device", "Samsung Galaxy A32"), ("Image", "Screenshots, 37 images")],
        "The messages on the phone agree with the screenshots. None of them was edited.",
    ),
    (
        "HARASSMENT",
        "Fake profile in a colleague's name",
        "A social media profile used the name and photo of an employee to insult others.",
        [("Laptop", "Acer Aspire 5"), ("Mobile device", "Vivo Y21")],
        "The browser of this laptop was logged in to the fake profile on six different days.",
    ),
    (
        "HARASSMENT",
        "Edited photo shared in a class group",
        "An edited photo of a student was sent to a class group of 58 people.",
        [("Mobile device", "Oppo A78")],
        "The original photo and the edited copy are both on this phone. The copy was made two minutes before it was sent.",
    ),
    (
        "MALWARE",
        "Ransomware on the finance computer",
        "Files on one finance computer were renamed and could not be opened. A note asked for payment.",
        [
            ("Computer", "HP EliteDesk 800 G5"),
            ("USB storage", "Unbranded 16 GB USB drive"),
            ("Network data", "Proxy log export, 3 days"),
        ],
        "The program was started from the USB drive at 10:42. It reached no other computer.",
    ),
    (
        "MALWARE",
        "Infected attachment opened by reception",
        "Reception opened an attachment named as a courier receipt. The virus scanner reported it ten minutes later.",
        [("Computer", "Dell OptiPlex 3080")],
        "The attachment started a hidden download. The download was blocked by the firewall.",
    ),
    (
        "MALWARE",
        "Password stealer in a free program",
        "Three people installed the same free converter, and their passwords were changed soon after.",
        [("Laptop", "Asus VivoBook 15")],
        "The converter copied the saved passwords of the browser and sent them to one address.",
    ),
    (
        "INTERNAL",
        "Marks changed after the deadline",
        "The marks of four students were raised three days after the results were locked.",
        [("Computer", "Dell OptiPlex 7080"), ("Digital document", "Marks database export")],
        "The changes were made from this computer with the account of a clerk who was on leave.",
    ),
    (
        "INTERNAL",
        "Project folder deleted overnight",
        "A shared folder with two years of design files was empty on Monday morning.",
        [("Hard drive", "Toshiba P300 1 TB"), ("Network data", "File server log export")],
        "One account deleted 4,318 files on Sunday between 22:05 and 22:09.",
    ),
    (
        "INTERNAL",
        "Shared account used for private sales",
        "The shared account of the workshop was used to sell parts on a market website.",
        [("Computer", "Lenovo ThinkCentre M720")],
        "Twenty-three offers were written on this computer during night shifts.",
    ),
    (
        "INTERNAL",
        "Attendance entered for absent staff",
        "The attendance system shows two people as present on days when the gate camera does not.",
        [("Other", "ZKTeco K40 attendance terminal"), ("Image", "Gate camera stills, 26 images")],
        "The entries were typed in by hand with the supervisor's code, not made with a finger.",
    ),
    (
        "INTERNAL",
        "Recordings missing from the camera system",
        "Two hours of recordings are missing from the evening when a projector disappeared.",
        [("Other", "Hikvision DS-7208 recorder"), ("Hard drive", "WD Purple 2 TB")],
        "The recorder was switched off by hand from 18:55 to 20:51. No recording was deleted.",
    ),
    (
        "OTHER",
        "Phone found in the library",
        "A locked phone was handed in at the library desk. Its owner could not be found.",
        [("Mobile device", "Infinix Hot 30")],
        "The lock screen shows an emergency contact. The contact confirmed who owns the phone.",
    ),
    (
        "OTHER",
        "Damaged recorder after a power cut",
        "A camera recorder did not start after a power cut. The recordings of that night are needed for an insurance claim.",
        [("Hard drive", "Seagate SkyHawk 4 TB")],
        "The disk is readable. The recording ends at 01:17, when the power failed.",
    ),
    (
        "OTHER",
        "Date of a scanned contract",
        "Two sides disagree about the date on which a contract was scanned.",
        [
            ("Digital document", "Scanned contract, 6 pages"),
            ("Computer", "Canon imageRUNNER 2206N"),
        ],
        "The scanner's own list shows one scan of six pages, eleven days after the date on the paper.",
    ),
    (
        "DATA_THEFT",
        "Lost laptop with patient lists",
        "A clinic laptop was left in a taxi and returned after two days.",
        [("Laptop", "Dell Latitude 3410")],
        "The laptop was not started while it was away. The disk is encrypted.",
    ),
    (
        "FRAUD",
        "Changed quotation in a tender",
        "One quotation in a sealed tender was lower than the paper copy that the bidder kept.",
        [("Digital document", "Tender file set, 9 PDF files"), ("Laptop", "HP 250 G8")],
        "The quotation was saved again after the closing time, with a price that is 4 percent lower.",
    ),
]

AUTHORITIES = [
    "Request letter FIN-{number}/{year}",
    "Order of the registrar {number}/{year}",
    "Complaint no. {number} of {year}",
    "Internal audit memo IA-{number}/{year}",
    "Director's written request {number}/{year}",
]
SOURCES = [
    "IT services office",
    "Security desk",
    "Finance department",
    "Registrar's office",
    "Hostel warden",
    "Head of department",
    "Human resources office",
]
CONDITIONS = [
    "Good, powered off",
    "Good, received in a sealed bag",
    "Scratches on the lid, powered off",
    "Used, no visible damage",
    "Small crack on one corner, works",
]
PURPOSES = [
    "Make a forensic copy",
    "Examination in the laboratory",
    "Second check of the copy",
    "Compare with the server logs",
]
OWNERS = ["the owner, against a signature", "the IT services office", "the head of department"]
# Every task has the tool, and the method that a person writes when the task is done.
TASKS = {
    "Make a forensic copy": (
        "FTK Imager 4.7",
        "Copied through a write blocker. The hash of the copy equals the first hash.",
    ),
    "Check the hash of the copy": (
        "X-Ways Forensics 21.1",
        "Calculated again on a second computer. Both values are equal.",
    ),
    "Read the browser history": (
        "Magnet AXIOM 7.10",
        "Read from the copy, sorted by time, and compared with the login records.",
    ),
    "List the USB devices that were used": (
        "Autopsy 4.21",
        "Read from the system registry of the copy.",
    ),
    "Talk to the system administrator": ("", "Meeting of 25 minutes. The notes are in the case."),
    "Collect the firewall logs": (
        "Wireshark 4.2",
        "Exported by the network team for the days of the event.",
    ),
    "Compare file times with the timeline": (
        "Autopsy 4.21",
        "File times were changed to local time before they were compared.",
    ),
    "Write the summary of findings": ("", "Written from the notes of the case."),
}
NOTES = [
    "Seal checked and photographed before opening. The number agrees with the label.",
    "The clock of the device is 4 minutes behind. Times in the report are corrected.",
    "The copy was made in 1 hour 52 minutes without read errors.",
    "Asked the IT services office for the login records of the same week.",
    "The device was put back in a new bag after the copy was made.",
]
METHODS = [
    "Each item was copied through a write blocker, and only the copy was examined. The hash of each copy equals the hash that was recorded first.",
    "The item was photographed, copied and sealed again. The examination used the copy. File times were compared with the server logs.",
    "The files were copied with their times. The hashes were recorded before and after the examination, and they are equal.",
]
LIMITS = [
    "An encrypted folder could not be opened. Its content is not part of this report.",
    "Deleted files were searched, but parts of them were already written over.",
    "The examination shows which account was used. It does not show who sat at the keyboard.",
]
RETURNED = [
    "Say how the copy was made, and with which tool.",
    "Please name the time zone of the times in finding 1.",
]

# The file that an investigator adds for each kind of item: its name and its first lines.
FILES = {
    "Network data": (
        "firewall_export.csv",
        "time,source,destination,port,action\n08:14:02,10.20.4.17,192.0.2.44,443,allow\n08:14:09,10.20.4.17,198.51.100.23,8080,deny\n08:15:31,10.20.4.31,192.0.2.44,443,allow\n",
    ),
    "Digital document": (
        "document_properties.txt",
        "File: scan_0041.pdf\nPages: 6\nCreated: 09:41\nChanged: 16:07\nProgram: Office scanner\n",
    ),
    "Image": (
        "image_list.csv",
        "file,taken,width,height\nIMG_0412.jpg,18:55:10,1920,1080\nIMG_0413.jpg,18:55:14,1920,1080\nIMG_0414.jpg,18:56:02,1920,1080\n",
    ),
    "Mobile device": (
        "message_export.csv",
        "time,direction,number,text\n19:02,in,+00 000 0000001,Call me when you are home\n19:05,out,+00 000 0000001,After eight\n21:47,in,+00 000 0000002,Did you send the file?\n",
    ),
}
DEFAULT_FILE = (
    "acquisition_log.txt",
    "Copy started: 10:05\nCopy finished: 11:57\nSectors with errors: 0\nWrite blocker: used\nVerified: yes\n",
)
