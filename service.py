import json
from fastapi import Request

class contactService:
    def __init__(self, app):
        self.app = app

    def getContacts(self):
        return list(self.app.state.contacts.values())
    
    def get(self, contact_id):
        return self.app.state.contacts.get(contact_id)

    def add(self, data):
        # get next ID
        new_id = self.app.state.next_id

        # increment next ID
        self.app.state.next_id += 1

        # create new contact
        contact = {"id": new_id, **data.model_dump()}
        self.app.state.contacts[new_id] = contact

        self.save_data()

        return contact

    def delete(self, contact_id):
        if contact_id in self.app.state.contacts:
            del self.app.state.contacts[contact_id]
            self.save_data()
            return True
        return False
    
    def save_data(self):
        with open("data.json", "w") as f:
            json.dump(list(self.app.state.contacts.values()), f, indent=2)



def get_contact_service(request: Request):
    return contactService(request.app)
