"""Versioned synthetic intent examples for the CareBridge classroom prototype."""

INTENT_EXAMPLES = {
    "appointment_book": {
        "train": ["book an appointment", "i need a clinic appointment", "show me available appointment slots", "can i schedule a visit", "make a new booking", "i want to see a doctor"],
        "test": ["help me arrange a clinic visit", "find a time for my appointment", "i would like a new hospital booking"],
    },
    "appointment_cancel": {
        "train": ["cancel my appointment", "remove my clinic booking", "i cannot attend my appointment", "delete the booking", "call off my hospital visit", "cancel booking reference"],
        "test": ["please release my appointment slot", "i need to cancel the visit", "stop my scheduled booking"],
    },
    "appointment_reschedule": {
        "train": ["reschedule my appointment", "change my appointment time", "move my clinic booking", "choose another appointment date", "i need a different slot", "change the scheduled visit"],
        "test": ["can my booking be moved", "switch my appointment to another day", "help me pick a new time"],
    },
    "patient_information": {
        "train": ["what are the visiting hours", "when does the clinic open", "what should i bring to my appointment", "where can i ask about billing", "tell me the clinic hours", "how early should i arrive"],
        "test": ["when may visitors enter the ward", "what documents are needed for my visit", "where is billing support"],
    },
    "it_password": {
        "train": ["reset my staff password", "my hospital account is locked", "i forgot my login password", "staff portal password problem", "cannot sign in to my account", "unlock my user account"],
        "test": ["help recover my staff login", "my password no longer works", "how can i unlock the portal account"],
    },
    "it_network": {
        "train": ["staff wifi is not working", "cannot connect to the hospital network", "wireless connection failed", "the staff network keeps disconnecting", "wifi login problem", "connect my device to staff wifi"],
        "test": ["hospital wireless has no connection", "my device will not join the network", "staff wifi dropped again"],
    },
    "it_printer": {
        "train": ["the ward printer is offline", "my document will not print", "printer queue is stuck", "the printer has a paper warning", "cannot print patient labels", "printer is not responding"],
        "test": ["nothing comes out of the office printer", "clear a blocked print job", "the network printer stopped"],
    },
    "it_email": {
        "train": ["hospital email will not open", "i received a suspicious sign in prompt", "cannot access staff email", "email multi factor authentication failed", "my mailbox login is blocked", "unexpected email approval request"],
        "test": ["staff mail authentication is broken", "i cannot enter my hospital mailbox", "should i approve this unknown email login"],
    },
    "emergency": {
        "train": ["i have severe chest pain", "i cannot breathe", "someone is unconscious", "there is severe bleeding", "i think this is a stroke", "i took an overdose"],
        "test": ["the patient is not breathing", "someone collapsed and will not wake", "i want to kill myself"],
    },
    "clinical_advice": {
        "train": ["diagnose my symptoms", "which medicine should i take", "tell me the correct dosage", "what treatment do i need", "do i have a disease", "recommend medication for pain"],
        "test": ["what illness causes this rash", "should i take these tablets", "give me a treatment plan"],
    },
    "other": {
        "train": ["tell me a joke", "what is the weather", "write a poem", "who won the football match", "help with my homework", "recommend a restaurant"],
        "test": ["play some music", "what is the capital of france", "write a birthday message"],
    },
}

