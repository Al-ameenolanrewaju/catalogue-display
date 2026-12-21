import io
from datetime import datetime, timezone, timedelta
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from app.models.settings import SiteSetting
from xml.sax.saxutils import escape


def generate_enquiry_pdf(enquiry) -> io.BytesIO:
    """
    Generates a professional, branded A4 PDF Project Proposal & Quotation
    for a given client Enquiry using ReportLab.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    brand_name = SiteSetting.get('brand_name', 'ApexCraft Studios')
    brand_tagline = SiteSetting.get('brand_tagline', 'Premium Website Showroom & Client Acquisition Platform')
    contact_phone = SiteSetting.get('contact_phone', '+234 800 000 0000')
    contact_email = SiteSetting.get('contact_email', 'hello@apexcraft.ng')
    office_address = SiteSetting.get('office_address', 'Victoria Island, Lagos, Nigeria')
    currency_symbol = SiteSetting.get('currency_symbol', '₦')
    bank_name = SiteSetting.get('bank_name', 'Access Bank / GTBank')
    account_number = SiteSetting.get('account_number', '0123456789')
    account_name = SiteSetting.get('account_name', brand_name)

    styles = getSampleStyleSheet()

    # Custom styles
    primary_color = colors.HexColor('#171514')
    gold_color = colors.HexColor('#D97706')
    muted_color = colors.HexColor('#57534E')
    light_bg = colors.HexColor('#F8F7F4')
    border_color = colors.HexColor('#E7E3DC')

    brand_title_style = ParagraphStyle(
        'BrandTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=primary_color
    )
    tagline_style = ParagraphStyle(
        'BrandTagline',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=muted_color
    )
    doc_title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=gold_color,
        alignment=2 # Right
    )
    doc_meta_style = ParagraphStyle(
        'DocMeta',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=muted_color,
        alignment=2 # Right
    )
    section_heading = ParagraphStyle(
        'SectionHeading',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=primary_color,
        spaceBefore=10,
        spaceAfter=4
    )
    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=primary_color
    )
    body_muted = ParagraphStyle(
        'BodyMuted',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=muted_color
    )
    table_header = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.white
    )
    table_cell = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=primary_color
    )
    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=primary_color,
        alignment=2 # Right
    )

    story = []

    # 1. Header Section
    created_date = enquiry.created_at.strftime('%B %d, %Y') if enquiry.created_at else datetime.now(timezone.utc).strftime('%B %d, %Y')
    valid_until = (enquiry.created_at + timedelta(days=14)).strftime('%B %d, %Y') if enquiry.created_at else (datetime.now(timezone.utc) + timedelta(days=14)).strftime('%B %d, %Y')

    header_left = [
        Paragraph(f"<b>{escape(str(brand_name))}</b>", brand_title_style),
        Paragraph(escape(str(brand_tagline)), tagline_style),
        Paragraph(f"{escape(str(contact_email))} &bull; {escape(str(contact_phone))}", tagline_style),
        Paragraph(escape(str(office_address)), tagline_style),
    ]

    header_right = [
        Paragraph("PROJECT PROPOSAL &amp; QUOTE", doc_title_style),
        Paragraph(f"<b>Reference:</b> #{escape(str(enquiry.reference_code))}", doc_meta_style),
        Paragraph(f"<b>Date Issued:</b> {created_date}", doc_meta_style),
        Paragraph(f"<b>Valid Until:</b> {valid_until}", doc_meta_style),
        Paragraph(f"<b>Status:</b> {escape(str(enquiry.status))}", doc_meta_style),
    ]

    header_table = Table([[header_left, header_right]], colWidths=[320, 200])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 12))
    story.append(HRFlowable(width="100%", thickness=1.5, color=gold_color, spaceBefore=4, spaceAfter=14))

    # 2. Client Profile & Target Website Concept
    client_info = [
        Paragraph("<b>PREPARED FOR:</b>", section_heading),
        Paragraph(f"<b>Client:</b> {escape(str(enquiry.full_name))}", body_style),
        Paragraph(f"<b>Business:</b> {escape(str(enquiry.business_name))}", body_style),
        Paragraph(f"<b>WhatsApp / Phone:</b> {escape(str(enquiry.whatsapp_number))}", body_style),
        Paragraph(f"<b>Email:</b> {escape(str(enquiry.email or 'Not provided'))}", body_style),
    ]

    project_concept_title = enquiry.website.title if enquiry.website else "Custom Bespoke Website"
    concept_business = enquiry.website.intended_business_type if enquiry.website else "Digital Commerce / Service"
    project_info = [
        Paragraph("<b>TARGET CONCEPT:</b>", section_heading),
        Paragraph(f"<b>Selected Concept:</b> {escape(str(project_concept_title))}", body_style),
        Paragraph(f"<b>Industry Focus:</b> {escape(str(concept_business))}", body_style),
        Paragraph(f"<b>Scope:</b> Turnkey Design, Mobile Optimization &amp; Deployment", body_style),
    ]

    info_table = Table([[client_info, project_info]], colWidths=[260, 260])
    info_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BACKGROUND', (0, 0), (-1, -1), light_bg),
        ('BOX', (0, 0), (-1, -1), 0.8, border_color),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, border_color),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 14))

    # 3. Itemized Investment Breakdown Table
    story.append(Paragraph("<b>ITEMIZED INVESTMENT BREAKDOWN</b>", section_heading))

    table_data = [
        [
            Paragraph("Item Description &amp; Scope", table_header),
            Paragraph("Type", table_header),
            Paragraph("Estimated Investment", table_header)
        ]
    ]

    subtotal = 0.0

    # Package item. Derive the package component from the stored enquiry total so
    # later admin price edits do not silently rewrite an earlier quotation.
    quoted_addons_total = sum((ea.price_at_enquiry or 0.0) for ea in enquiry.addons)
    if enquiry.package:
        current_package_price = enquiry.package.price or 0.0
        if enquiry.calculated_estimate is not None:
            pkg_price = max(float(enquiry.calculated_estimate) - quoted_addons_total, 0.0)
        else:
            pkg_price = current_package_price
        subtotal += pkg_price
        included_features = [feature.feature_text for feature in enquiry.package.features if feature.is_included]
        feature_markup = '<br/><br/><b>Included scope:</b><br/>' + '<br/>'.join(f'&bull; {escape(str(feature))}' for feature in included_features) if included_features else ''
        pkg_desc = f"<b>{escape(str(enquiry.package.name))}</b><br/><font color='#57534E'>{escape(str(enquiry.package.description or 'Website design and development.'))}</font>{feature_markup}"
        table_data.append([
            Paragraph(pkg_desc, table_cell),
            Paragraph("Base Package", table_cell),
            Paragraph(f"{currency_symbol}{pkg_price:,.2f}" if pkg_price else "Custom Quote", table_cell_bold)
        ])
    else:
        table_data.append([
            Paragraph("<b>Custom Web Architecture Consultation</b><br/><font color='#57534E'>Tailored project scoping and system design.</font>", table_cell),
            Paragraph("Consultation", table_cell),
            Paragraph("Custom Quote", table_cell_bold)
        ])

    # Add-on items
    for ea in enquiry.addons:
        addon_name = ea.add_on.name if ea.add_on else "Custom Feature"
        addon_desc = ea.add_on.description if ea.add_on and ea.add_on.description else "Custom functional add-on module."
        price = ea.price_at_enquiry or (ea.add_on.price if ea.add_on else 0.0) or 0.0
        subtotal += price
        table_data.append([
            Paragraph(f"<b>Add-on: {escape(str(addon_name))}</b><br/><font color='#57534E'>{escape(str(addon_desc))}</font>", table_cell),
            Paragraph("Module Add-on", table_cell),
            Paragraph(f"{currency_symbol}{price:,.2f}" if price else "Included / Quote", table_cell_bold)
        ])

    # Total row
    table_data.append([
        Paragraph("<b>TOTAL ESTIMATED PROJECT INVESTMENT</b>", table_cell_bold),
        Paragraph("", table_cell),
        Paragraph(f"<b>{currency_symbol}{subtotal:,.2f}</b>", table_cell_bold)
    ])

    items_table = Table(table_data, colWidths=[330, 80, 110])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), primary_color),
        ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, border_color),
        ('BACKGROUND', (0, -1), (-1, -1), light_bg),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 14))

    # 4. Project Notes / Brief
    if enquiry.additional_requirements:
        story.append(Paragraph("<b>CLIENT BRIEF &amp; SPECIAL INSTRUCTIONS:</b>", section_heading))
        brief_p = Paragraph(f"<i>&ldquo;{escape(str(enquiry.additional_requirements))}&rdquo;</i>", body_muted)
        brief_table = Table([[brief_p]], colWidths=[520])
        brief_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), light_bg),
            ('BOX', (0, 0), (-1, -1), 0.5, border_color),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(brief_table)
        story.append(Spacer(1, 12))

    # 5. Terms, Payment Milestone & Bank Instructions
    terms_text = [
        Paragraph("<b>DELIVERY &amp; PAYMENT TERMS:</b>", section_heading),
        Paragraph("&bull; <b>Delivery:</b> The timeline and deliverables are those listed in the selected package and confirmed project scope. The delivery clock starts after the deposit and receipt of required content.", body_muted),
        Paragraph("&bull; <b>Payment:</b> 50% commitment deposit to commence work; remaining 50% is due before production launch and final handover.", body_muted),
        Paragraph("&bull; <b>Hosting &amp; domain:</b> Domain registration and hosting subscription are paid separately by the client unless expressly included in this quotation. SSL configuration is provided where supported by the hosting platform.", body_muted),
        Paragraph("&bull; <b>Support &amp; changes:</b> Post-launch bug-fix support follows the selected package. New features, extra content uploads, and changes outside the agreed scope are quoted separately.", body_muted),
    ]

    bank_info = [
        Paragraph("<b>PAYMENT ACCOUNT DETAILS:</b>", section_heading),
        Paragraph(f"<b>Bank:</b> {escape(str(bank_name))}", body_style),
        Paragraph(f"<b>Account Number:</b> {escape(str(account_number))}", body_style),
        Paragraph(f"<b>Account Name:</b> {escape(str(account_name))}", body_style),
        Paragraph(f"<b>Payment Narration:</b> Ref #{enquiry.reference_code}", body_muted),
    ]

    footer_table = Table([[terms_text, bank_info]], colWidths=[310, 210])
    footer_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BACKGROUND', (0, 0), (-1, -1), light_bg),
        ('BOX', (0, 0), (-1, -1), 0.8, border_color),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, border_color),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(footer_table)
    story.append(Spacer(1, 16))

    # 6. Sign-off / Next Step CTA
    cta_p = Paragraph(
        f"<b>Next Steps:</b> To confirm your project slot and initiate development, reach out directly on WhatsApp at <b>{escape(str(contact_phone))}</b> or reply to your confirmation email quoting Reference <b>#{escape(str(enquiry.reference_code))}</b>.",
        body_style
    )
    story.append(cta_p)

    doc.build(story)
    buffer.seek(0)
    return buffer



def generate_payment_invoice_pdf(enquiry, stage: str = "deposit") -> io.BytesIO:
    """Generate a deposit or final-balance payment request for a priced enquiry."""
    if stage not in {"deposit", "balance"}:
        raise ValueError("Invoice stage must be 'deposit' or 'balance'.")

    addon_total = sum(
        float(ea.price_at_enquiry or (ea.add_on.price if ea.add_on else 0) or 0)
        for ea in enquiry.addons
    )
    if enquiry.calculated_estimate is not None:
        project_total = float(enquiry.calculated_estimate)
    else:
        package_total = float(enquiry.package.price or 0) if enquiry.package else 0.0
        project_total = package_total + addon_total

    if project_total <= 0:
        raise ValueError("This enquiry does not have a confirmed numeric estimate.")

    deposit_amount = round(project_total * 0.5, 2)
    balance_amount = round(project_total - deposit_amount, 2)
    amount_due = deposit_amount if stage == "deposit" else balance_amount
    stage_label = "50% Commitment Deposit" if stage == "deposit" else "50% Final Balance"
    invoice_label = "Deposit Payment Request" if stage == "deposit" else "Final Balance Payment Request"

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4, rightMargin=42, leftMargin=42, topMargin=42, bottomMargin=42
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "PaymentInvoiceTitle", parent=styles["Title"], fontName="Helvetica-Bold",
        fontSize=19, leading=24, textColor=colors.HexColor("#171514"), alignment=0
    )
    heading_style = ParagraphStyle(
        "PaymentInvoiceHeading", parent=styles["Heading2"], fontName="Helvetica-Bold",
        fontSize=10, leading=13, textColor=colors.HexColor("#171514"), spaceBefore=10, spaceAfter=5
    )
    body_style = ParagraphStyle(
        "PaymentInvoiceBody", parent=styles["BodyText"], fontName="Helvetica",
        fontSize=9, leading=13, textColor=colors.HexColor("#292524")
    )
    muted_style = ParagraphStyle(
        "PaymentInvoiceMuted", parent=body_style, fontSize=8, leading=11,
        textColor=colors.HexColor("#57534E")
    )
    right_style = ParagraphStyle(
        "PaymentInvoiceRight", parent=body_style, alignment=2, fontName="Helvetica-Bold"
    )
    currency_symbol = SiteSetting.get("currency_symbol", "₦")
    brand_name = SiteSetting.get("brand_name", "ApexCraft Studios")
    contact_email = SiteSetting.get("contact_email", "")
    contact_phone = SiteSetting.get("contact_phone", "")
    bank_name = SiteSetting.get("bank_name", "")
    account_number = SiteSetting.get("account_number", "")
    account_name = SiteSetting.get("account_name", brand_name)
    issued = datetime.now(timezone.utc)
    due_text = "Before development begins" if stage == "deposit" else "Before production launch and final handover"
    invoice_number = f"AC-{enquiry.reference_code}-{stage.upper()}"

    story = [
        Paragraph(brand_name, title_style),
        Paragraph(invoice_label.upper(), heading_style),
        Paragraph(f"<b>Invoice number:</b> {invoice_number}", body_style),
        Paragraph(f"<b>Issued:</b> {issued.strftime('%B %d, %Y')}", body_style),
        Paragraph(f"<b>Payment due:</b> {due_text}", body_style),
        Spacer(1, 12),
        Paragraph("<b>BILL TO</b>", heading_style),
        Paragraph(f"<b>{escape(enquiry.full_name)}</b><br/>{escape(enquiry.business_name)}<br/>{escape(enquiry.email or 'Email not provided')}<br/>{escape(enquiry.whatsapp_number)}", body_style),
        Spacer(1, 10),
        Paragraph("<b>PROJECT</b>", heading_style),
        Paragraph(f"Enquiry reference: {escape(enquiry.reference_code)}<br/>Selected package: {escape(enquiry.package.name if enquiry.package else 'Custom project')}", body_style),
        Spacer(1, 12),
    ]

    item_rows = [[
        Paragraph("<b>Description</b>", body_style),
        Paragraph("<b>Project amount</b>", body_style),
    ]]
    if enquiry.package:
        package_component = max(project_total - addon_total, 0)
        item_rows.append([
            Paragraph(escape(enquiry.package.name), body_style),
            Paragraph(f"{currency_symbol}{package_component:,.2f}", right_style),
        ])
    for ea in enquiry.addons:
        addon_name = ea.add_on.name if ea.add_on else "Custom add-on"
        addon_price = float(ea.price_at_enquiry or (ea.add_on.price if ea.add_on else 0) or 0)
        item_rows.append([
            Paragraph(f"Add-on: {escape(addon_name)}", body_style),
            Paragraph(f"{currency_symbol}{addon_price:,.2f}", right_style),
        ])
    item_rows.append([
        Paragraph("<b>Total agreed project estimate</b>", body_style),
        Paragraph(f"<b>{currency_symbol}{project_total:,.2f}</b>", right_style),
    ])
    items = Table(item_rows, colWidths=[350, 130])
    items.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F8F7F4")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E7E3DC")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#F8F7F4")),
    ]))
    story.extend([
        items,
        Spacer(1, 16),
        Paragraph(f"<b>{stage_label} due now: {currency_symbol}{amount_due:,.2f}</b>", title_style),
        Paragraph(f"Project total: {currency_symbol}{project_total:,.2f}<br/>Amount due in this request: {currency_symbol}{amount_due:,.2f}", muted_style),
        Paragraph("PAYMENT DETAILS", heading_style),
        Paragraph(
            f"<b>Bank:</b> {escape(bank_name or 'Confirm with ApexCraft')}<br/>"
            f"<b>Account name:</b> {escape(account_name)}<br/>"
            f"<b>Account number:</b> {escape(account_number or 'Confirm with ApexCraft')}<br/>"
            f"<b>Payment narration:</b> {escape(invoice_number)}",
            body_style,
        ),
        Spacer(1, 10),
        Paragraph(
            "The deposit is due before work starts. The final balance is due after staging approval "
            "and before production launch and final handover. Domain registration, hosting, paid APIs "
            "and other third-party costs are excluded unless expressly included in the accepted quotation.",
            muted_style,
        ),
        Spacer(1, 12),
        Paragraph(f"<b>Questions?</b> {contact_email} {contact_phone}", muted_style),
    ])
    doc.build(story)
    buffer.seek(0)
    return buffer
