"""Organizations: making one, asking to join, roles, and that no organization sees another."""

import pytest

from organizations.models import JoinRequest, Membership, OrgRole

from .conftest import Browser, make_user

pytestmark = pytest.mark.django_db

NEW_CASE = {"title": "Changed invoice", "authority": "Letter 3", "investigators": []}


def new_lab(owner_name: str, lab: str):
    owner = make_user(owner_name, organization=None)
    assert Browser(owner).send("POST", "organization", {"name": lab}).status_code == 201
    return owner


def ask(person, lab_name: str):
    labs = Browser(person).get("/api/organizations").json()
    [lab] = [one for one in labs if one["name"] == lab_name]
    return Browser(person).send("POST", f"organizations/{lab['id']}/join", {"message": "Hello"})


def test_the_person_who_makes_an_organization_owns_it():
    owner = new_lab("Rania", "North Lab")
    answer = Browser(owner).get("/api/organization").json()
    # The screens read every list, so each one is there even when empty.
    assert (answer["my_requests"], answer["invitations"]) == ([], [])
    data = answer["organization"]
    assert (data["name"], data["my_role"]) == ("North Lab", OrgRole.OWNER)
    assert Browser(owner).send("POST", "organization", {"name": "Second"}).status_code == 409
    other = make_user("Kamran", organization=None)
    taken = Browser(other).send("POST", "organization", {"name": "north lab"})
    assert taken.status_code == 400


def test_a_new_person_asks_and_the_owner_accepts_with_a_role():
    owner, other_owner = new_lab("Rania", "North Lab"), new_lab("Saad", "South Lab")
    person = make_user("Noor", organization=None)
    assert ask(person, "North Lab").status_code == 201
    assert ask(person, "North Lab").status_code == 409
    assert ask(person, "South Lab").status_code == 201
    [waiting] = Browser(owner).get("/api/organization").json()["organization"]["requests"]
    # The other owner cannot see or answer a request made to North Lab.
    their_side = Browser(other_owner).get("/api/organization").json()["organization"]
    assert waiting["id"] not in [one["id"] for one in their_side["requests"]]
    accept = f"join-requests/{waiting['id']}/accept"
    assert Browser(other_owner).send("POST", accept, {"role": "MANAGER"}).status_code == 404
    assert Browser(owner).send("POST", accept, {"role": "OWNER"}).status_code == 400
    assert Browser(owner).send("POST", accept, {"role": "MANAGER"}).status_code == 200
    assert person.membership.role == OrgRole.MANAGER
    # The request to South Lab is no longer needed.
    assert set(JoinRequest.objects.values_list("state", flat=True)) == {"ACCEPTED", "WITHDRAWN"}
    assert Browser(owner).send("POST", accept, {"role": "MEMBER"}).status_code == 409


def test_the_owner_can_refuse():
    owner = new_lab("Rania", "North Lab")
    person = make_user("Noor", organization=None)
    request_id = ask(person, "North Lab").json()["id"]
    assert Browser(owner).send("POST", f"join-requests/{request_id}/refuse").status_code == 204
    assert Browser(person).get("/api/organization").json() == {
        "organization": None,
        "my_requests": [],
        "invitations": [],
    }
    # Both notices open the page where the person can act.
    page = "/organization"
    assert list(owner.notifications.values_list("kind", "link")) == [("JOIN_ASKED", page)]
    assert list(person.notifications.values_list("kind", "link")) == [("JOIN_REFUSED", page)]


def test_only_the_owner_answers_requests_and_changes_roles():
    owner = new_lab("Rania", "North Lab")
    person = make_user("Noor", organization=None)
    request_id = ask(person, "North Lab").json()["id"]
    Browser(owner).send("POST", f"join-requests/{request_id}/accept", {"role": "MEMBER"})
    member = f"organization/members/{person.pk}"
    assert Browser(person).send("PATCH", member, {"role": "MANAGER"}).status_code == 403
    assert Browser(owner).send("PATCH", member, {"role": "MANAGER"}).status_code == 200
    myself = f"organization/members/{owner.pk}"
    assert Browser(owner).send("PATCH", myself, {"role": "MEMBER"}).status_code == 409
    owner.refresh_from_db()
    assert owner.membership.role == OrgRole.OWNER


def test_only_an_owner_or_case_manager_opens_cases():
    member, manager = make_user("Ali"), make_user("Sana", can_create_cases=True)
    assert Browser(member).send("POST", "cases", NEW_CASE).status_code == 403
    assert Browser(manager).send("POST", "cases", NEW_CASE).status_code == 201
    loner = make_user("Kamran", organization=None)
    assert Browser(loner).send("POST", "cases", NEW_CASE).status_code == 403


def test_no_organization_sees_another_ones_people_or_cases():
    sana, ali = make_user("Sana", can_create_cases=True), make_user("Ali")
    rival = make_user("Saad", can_create_cases=True, organization="Rival lab")
    stranger = make_user("Zoya", organization="Rival lab")
    people = {one["name"] for one in Browser(sana).get("/api/people").json()}
    assert people == {"Sana", "Ali"}
    # A person of another organization cannot be put into my case.
    refused = Browser(sana).send("POST", "cases", NEW_CASE | {"investigators": [str(stranger.pk)]})
    assert refused.status_code == 400
    case_id = Browser(sana).send("POST", "cases", NEW_CASE | {"investigators": [str(ali.pk)]})
    case_id = case_id.json()["id"]
    for outsider in (rival, stranger):
        assert Browser(outsider).get(f"/api/cases/{case_id}").status_code == 404
        assert Browser(outsider).get("/api/cases").json()["results"] == []
        assert Browser(outsider).get("/api/evidence").json()["results"] == []
    add = {"user": str(stranger.pk), "role": "ANALYST"}
    assert Browser(sana).send("POST", f"cases/{case_id}/members", add).status_code == 400


def test_the_list_of_organizations_holds_only_names():
    new_lab("Rania", "North Lab")
    [lab] = Browser(make_user("Noor", organization=None)).get("/api/organizations").json()
    assert set(lab) == {"id", "name"}


def test_the_owner_invites_and_only_the_invited_person_answers(
    mailoutbox, django_capture_on_commit_callbacks
):
    owner = new_lab("Rania", "North Lab")
    person, stranger = make_user("Noor", organization=None), make_user("Kamran", organization=None)
    invite = {"email": "NOOR@example.com", "role": "MANAGER"}
    with django_capture_on_commit_callbacks(execute=True):
        sent = Browser(owner).send("POST", "organization/invitations", invite)
    assert sent.status_code == 201
    assert [mail.to for mail in mailoutbox] == [["noor@example.com"]]
    assert "North Lab" in mailoutbox[0].body
    assert Browser(owner).send("POST", "organization/invitations", invite).status_code == 409
    [waiting] = Browser(person).get("/api/organization").json()["invitations"]
    accept = f"invitations/{waiting['id']}/accept"
    assert Browser(stranger).send("POST", accept).status_code == 404
    assert Browser(owner).send("POST", accept).status_code == 404
    assert Browser(person).send("POST", accept).status_code == 200
    assert person.membership.role == OrgRole.MANAGER
    assert Browser(person).send("POST", accept).status_code == 409


def test_an_invitation_can_be_declined():
    owner = new_lab("Rania", "North Lab")
    person, stranger = make_user("Noor", organization=None), make_user("Kamran", organization=None)
    invite = {"email": person.email, "role": "MEMBER"}
    sent = Browser(owner).send("POST", "organization/invitations", invite).json()
    decline = f"invitations/{sent['id']}/decline"
    assert Browser(stranger).send("POST", decline).status_code == 404
    assert Browser(person).send("POST", decline).status_code == 200
    assert Browser(owner).get("/api/organization").json()["organization"]["invited"] == []
    assert not hasattr(person, "membership")


def test_inviting_needs_an_account_and_a_person_without_an_organization():
    owner = new_lab("Rania", "North Lab")
    taken = make_user("Ali")
    nobody = {"email": "nobody@example.com", "role": "MEMBER"}
    assert Browser(owner).send("POST", "organization/invitations", nobody).status_code == 400
    busy = {"email": taken.email, "role": "MEMBER"}
    assert Browser(owner).send("POST", "organization/invitations", busy).status_code == 409
    assert Browser(taken).send("POST", "organization/invitations", busy).status_code == 403


def test_the_owner_is_emailed_unless_they_turned_it_off(
    mailoutbox, django_capture_on_commit_callbacks
):
    owner = new_lab("Rania", "North Lab")
    with django_capture_on_commit_callbacks(execute=True):
        ask(make_user("Noor", organization=None), "North Lab")
    assert [mail.to for mail in mailoutbox] == [[owner.email]]
    off = Browser(owner).send("PATCH", "me/settings", {"email_notifications": False})
    assert off.json()["email_notifications"] is False
    with django_capture_on_commit_callbacks(execute=True):
        ask(make_user("Saad", organization=None), "North Lab")
    assert len(mailoutbox) == 1


def test_only_the_owner_sees_the_emails_of_members():
    owner = new_lab("Rania", "North Lab")
    person = make_user("Noor", organization=None)
    sent = Browser(owner).send(
        "POST", "organization/invitations", {"email": person.email, "role": "MEMBER"}
    )
    Browser(person).send("POST", f"invitations/{sent.json()['id']}/accept")
    seen_by_owner = Browser(owner).get("/api/organization").json()["organization"]["members"]
    seen_by_member = Browser(person).get("/api/organization").json()["organization"]["members"]
    assert all("email" in one for one in seen_by_owner)
    assert not any("email" in one for one in seen_by_member)
    assert all("email" not in one for one in Browser(owner).get("/api/people").json())


def test_a_site_administrator_stays_outside_organizations():
    admin = make_user("Omar", is_staff=True)
    assert Browser(admin).send("POST", "organization", {"name": "Admin lab"}).status_code == 409
    assert Browser(admin).get("/api/people").status_code == 403


def test_without_an_organization_the_people_list_is_empty(team):
    """A manager whose membership is gone must not see everyone who has no organization."""
    make_user("Noor", organization=None)
    Membership.objects.filter(user=team.sana).delete()
    assert Browser(team.sana).get("/api/people").json() == []
