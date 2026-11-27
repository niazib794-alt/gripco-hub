"""GRIPCO Marketing & Sales page (mobile-first). Nothing is posted automatically."""
from datetime import date

import streamlit as st

import approval
import competitors
import content
import intent
import platforms
import publishing
import report
import storage
import tracking
from config import MARKETS, PRODUCTS
from evidence import ALLOWED_SOURCES, Lead, check

st.set_page_config(page_title="GRIPCO Marketing", page_icon="📈", layout="centered")
st.title("GRIPCO • Marketing & Sales")
st.caption("You approve every post. The system only prepares drafts, checks proof and reads the numbers you import.")

data = storage.load()
SECTIONS = ["Dashboard", "Product", "Buyer leads", "Competitors", "Content", "Approvals",
            "Sales & analytics", "Weekly report", "Platforms", "Backup"]
section = st.selectbox("Section", SECTIONS)
product_names = [p["name"] for p in PRODUCTS]

if section == "Dashboard":
    status_counts = {}
    for c in data["content"]:
        status_counts[c["status"]] = status_counts.get(c["status"], 0) + 1
    st.metric("Buyer leads with proof", len(data["leads"]))
    st.metric("Competitor notes", len(data["competitors"]))
    st.metric("Content items", len(data["content"]))
    st.write("Content by status: " + (", ".join(f"{k} {v}" for k, v in status_counts.items()) or "none yet"))
    st.write(f"Sales rows imported: {len(data['sales'])} • Analytics rows: {len(data['analytics'])}")

elif section == "Product":
    for p in PRODUCTS:
        st.subheader(p["name"])
        st.write("Link: " + (p["link"] or "NOT SET (drafts are blocked until you add it in config.py)"))
        st.write("Price: " + (p["price"] or "NOT SET"))
        st.write("Features: " + "; ".join(p["features"]))

elif section == "Buyer leads":
    with st.form("lead"):
        source = st.selectbox("Where you found it", sorted(ALLOWED_SOURCES))
        url = st.text_input("Public link (https://)")
        seen = st.date_input("Date you saw it", value=date.today())
        problem = st.text_area("The buyer's problem, in your own words (10 to 400 characters)")
        market = st.selectbox("Market", MARKETS)
        ok_btn = st.form_submit_button("Check and add")
    if ok_btn:
        lead = Lead(source=source, url=url.strip(), seen_on=seen.isoformat(), problem=problem, market=market)
        ok, why = check(lead)
        if not ok:
            st.error(why)
        elif any(l["url"] == lead.url for l in data["leads"]):
            st.warning("This link is already on file.")
        else:
            stage, hits = intent.classify(problem)
            data["leads"].append({"url": lead.url, "source": source, "seen_on": lead.seen_on, "market": market,
                                  "problem": problem.strip(), "stage": stage, "hits": hits})
            storage.save(data)
            st.success(f"Added. Buyer stage (rule-based): {stage}")
    for l in data["leads"]:
        st.write(f"**{l['source']}** • {l['seen_on']} • {l['market']} • stage: {l['stage']}")
        st.caption(l["url"])

elif section == "Competitors":
    with st.form("comp"):
        name = st.text_input("Competitor or seller name")
        product = st.text_input("Their product")
        price = st.text_input("Price as shown (text)")
        url = st.text_input("Public link (https://)")
        seen = st.date_input("Date you saw it", value=date.today(), key="comp_date")
        notes = st.text_area("Notes (what buyers say; no copying of their content)")
        add_btn = st.form_submit_button("Save competitor note")
    if add_btn:
        try:
            competitors.add(data, name, product, price, url, seen.isoformat(), notes)
            storage.save(data)
            st.success("Saved with its source and date.")
        except ValueError as err:
            st.error(str(err))
    for c in data["competitors"]:
        st.write(f"**{c['name']}** • {c['product']} • {c['price']} • {c['seen_on']}")
        st.caption(c["source_url"])

elif section == "Content":
    product = next(p for p in PRODUCTS if p["name"] == st.selectbox("Product", product_names))
    platform = st.selectbox("Platform", sorted(content.FORMATS))
    keyword = st.text_input("Keyword this content targets")
    if st.button("Create draft"):
        try:
            item = content.make_item(product, platform, keyword)
            data["content"].append(item)
            storage.save(data)
            st.success("Draft created. It needs review and approval before anything is posted.")
        except ValueError as err:
            st.error(str(err))
    for c in data["content"]:
        st.write(f"**{c['format']} • {c['platform']}** • {c['status']}")
        st.text_area("Body", c["body"], key=f"body_{c['id']}")

elif section == "Approvals":
    if not data["content"]:
        st.info("No content yet.")
    for c in data["content"]:
        st.write(f"**{c['platform']} • {c['title']}** • status: {c['status']}")
        col_a, col_b = st.columns(2)
        with col_a:
            if c["status"] in ("draft", "needs_revision") and st.button("Send to review", key=f"rev_{c['id']}"):
                approval.move(c, "under_review")
                storage.save(data)
                st.rerun()
            name = st.text_input("Your name to approve", key=f"name_{c['id']}")
            if c["status"] == "under_review" and st.button("Approve", key=f"ok_{c['id']}"):
                try:
                    approval.move(c, "approved", by=name)
                    storage.save(data)
                    st.rerun()
                except ValueError as err:
                    st.error(str(err))
        with col_b:
            if c["status"] == "under_review" and st.button("Needs revision", key=f"nr_{c['id']}"):
                approval.move(c, "needs_revision")
                storage.save(data)
                st.rerun()
            if c["status"] == "approved" and st.button("I posted it myself", key=f"pub_{c['id']}"):
                approval.move(c, "published")
                storage.save(data)
                st.rerun()
    st.subheader("Ready to post (copy by hand)")
    st.text_area("Pack", publishing.ready_pack(data["content"]), height=200)

elif section == "Sales & analytics":
    st.write("Import the sales CSV from your sales platform: columns order_id, date, amount, source.")
    up = st.file_uploader("Sales CSV", type=["csv"], key="sales_csv")
    if up and st.button("Import sales"):
        try:
            added, skipped = tracking.import_sales(data, up.getvalue().decode("utf-8"))
            storage.save(data)
            st.success(f"Added {added} orders. Skipped {skipped} already on file.")
        except ValueError as err:
            st.error(str(err))
    st.write("Import analytics CSV: columns date, platform, campaign, clicks, visits.")
    up2 = st.file_uploader("Analytics CSV", type=["csv"], key="an_csv")
    if up2 and st.button("Import analytics"):
        try:
            added, skipped = tracking.import_analytics(data, up2.getvalue().decode("utf-8"))
            storage.save(data)
            st.success(f"Added {added} rows. Skipped {skipped} already on file.")
        except ValueError as err:
            st.error(str(err))

elif section == "Weekly report":
    st.code(report.weekly_report(data, date.today()), language="markdown")

elif section == "Platforms":
    for p in platforms.PLATFORMS:
        st.write(f"**{p['name']}** • status: {p['status']} • verified: {'yes' if p['verified'] else 'no'}")
        st.caption(p["needs"])

elif section == "Backup":
    st.download_button("Download backup (JSON)", storage.export_text(data), file_name="gripco_backup.json",
                       mime="application/json")
    up3 = st.file_uploader("Restore from a backup file", type=["json"], key="restore")
    if up3 and st.button("Restore now (replaces current data)"):
        try:
            storage.save(storage.import_text(up3.getvalue().decode("utf-8")))
            st.success("Restored. Reload the page.")
        except (ValueError, KeyError) as err:
            st.error(str(err))
