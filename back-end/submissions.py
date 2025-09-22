import os
import json
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
import pdfkit
import io

class SubmissionHandler:
    def __init__(self, upload_folder, email_config):
        self.upload_folder = upload_folder
        self.email_config = email_config
        os.makedirs(upload_folder, exist_ok=True)
        
        # Configure pdfkit to use the installed wkhtmltopdf
        try:
            # For Windows
            self.pdfkit_config = pdfkit.configuration(wkhtmltopdf='C:/Program Files/wkhtmltopdf/bin/wkhtmltopdf.exe')
        except:
            try:
                # For Linux/Unix systems
                self.pdfkit_config = pdfkit.configuration(wkhtmltopdf='/usr/bin/wkhtmltopdf')
            except:
                # Fallback
                self.pdfkit_config = pdfkit.configuration()
    
    def generate_pdf(self, application_data, form_type="job"):
        # Generate HTML content
        if form_type == "job":
            html_content = self._generate_job_application_html(application_data)
        else:
            html_content = self._generate_service_application_html(application_data)
        
        # Convert HTML to PDF
        try:
            options = {
                'page-size': 'Letter',
                'margin-top': '0.75in',
                'margin-right': '0.75in',
                'margin-bottom': '0.75in',
                'margin-left': '0.75in',
                'encoding': "UTF-8",
                'no-outline': None
            }
            
            pdf_bytes = pdfkit.from_string(html_content, False, configuration=self.pdfkit_config, options=options)
            pdf_buffer = io.BytesIO(pdf_bytes)
            return pdf_buffer
        except Exception as e:
            print(f"PDF generation error: {e}")
            # Fallback: create a simple text PDF
            return self._generate_text_fallback(application_data, form_type)
    
    def _generate_text_fallback(self, application_data, form_type):
        # Simple text fallback if PDF generation fails
        buffer = io.BytesIO()
        if form_type == "job":
            content = f"RenArc Group Job Application\n\nName: {application_data.get('legalName', '')}\nEmail: {application_data.get('email', '')}"
        else:
            content = f"RenArc Group Service Inquiry\n\nName: {application_data.get('name', '')}\nEmail: {application_data.get('email', '')}"
        
        buffer.write(content.encode('utf-8'))
        buffer.seek(0)
        return buffer
    
    def _generate_job_application_html(self, application_data):
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>RenArc Group - Job Application</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }}
                h1 {{ color: #4a622c; border-bottom: 2px solid #d4af37; padding-bottom: 10px; }}
                h2 {{ color: #4a622c; margin-top: 30px; border-bottom: 1px solid #eee; padding-bottom: 5px; }}
                .section {{ margin-bottom: 30px; }}
                .label {{ font-weight: bold; display: inline-block; width: 200px; }}
                .value {{ display: inline-block; }}
                .subsection {{ margin-left: 20px; margin-top: 15px; }}
            </style>
        </head>
        <body>
            <h1>RenArc Group - Job Application</h1>
            <p><strong>Submission Date:</strong> {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
            
            <div class="section">
                <h2>Personal Information</h2>
                <p><span class="label">Legal Name:</span> <span class="value">{application_data.get('legalName', 'Not provided')}</span></p>
                <p><span class="label">Preferred Name:</span> <span class="value">{application_data.get('preferredName', 'Not provided')}</span></p>
                <p><span class="label">Email:</span> <span class="value">{application_data.get('email', 'Not provided')}</span></p>
                <p><span class="label">Phone:</span> <span class="value">{application_data.get('phone', 'Not provided')} ({application_data.get('phoneType', 'Not specified')})</span></p>
                <p><span class="label">Address:</span> <span class="value">{application_data.get('address', 'Not provided')}</span></p>
                <p><span class="label">City, State, ZIP:</span> <span class="value">{application_data.get('city', 'Not provided')}, {application_data.get('state', 'Not provided')} {application_data.get('zipcode', 'Not provided')}</span></p>
            </div>
            
            <div class="section">
                <h2>Work Eligibility</h2>
                <p><span class="label">Work Authorization:</span> <span class="value">{application_data.get('workAuthorization', 'Not specified')}</span></p>
                <p><span class="label">Visa Sponsorship Needed:</span> <span class="value">{application_data.get('visaSponsorship', 'Not specified')}</span></p>
                <p><span class="label">Over 18:</span> <span class="value">{application_data.get('over18', 'Not specified')}</span></p>
                <p><span class="label">Driver's License:</span> <span class="value">{application_data.get('driversLicense', 'Not specified')}</span></p>
                <p><span class="label">Available Start Date:</span> <span class="value">{application_data.get('startDate', 'Not specified')}</span></p>
            </div>
            
            <div class="section">
                <h2>Work Preferences</h2>
                <p><span class="label">Willing to Relocate:</span> <span class="value">{application_data.get('relocate', 'Not specified')}</span></p>
                <p><span class="label">Willing to Travel:</span> <span class="value">{application_data.get('travel', 'Not specified')}</span></p>
                <p><span class="label">Travel Percentage:</span> <span class="value">{application_data.get('travelPercentage', 'Not specified')}%</span></p>
                <p><span class="label">Willing to Work Overtime:</span> <span class="value">{application_data.get('overtime', 'Not specified')}</span></p>
            </div>
            
            <div class="section">
                <h2>Skills</h2>
                <p><span class="label">Technical Skills:</span> <span class="value">{application_data.get('technicalSkills', 'Not provided')}</span></p>
                <p><span class="label">Soft Skills:</span> <span class="value">{application_data.get('softSkills', 'Not provided')}</span></p>
                <p><span class="label">Languages:</span> <span class="value">{application_data.get('languages', 'Not provided')}</span></p>
            </div>
            
            <div class="section">
                <h2>EEO Information</h2>
                <p><span class="label">Gender:</span> <span class="value">{application_data.get('gender', 'Not specified')}</span></p>
                <p><span class="label">Ethnicity:</span> <span class="value">{application_data.get('ethnicity', 'Not specified')}</span></p>
                <p><span class="label">Veteran Status:</span> <span class="value">{application_data.get('veteranStatus', 'Not specified')}</span></p>
                <p><span class="label">Disability Status:</span> <span class="value">{application_data.get('disabilityStatus', 'Not specified')}</span></p>
            </div>
            
            <div class="section">
                <h2>Education</h2>
                {"".join([f'''
                <div class="subsection">
                    <h3>Education #{i+1}</h3>
                    <p><span class="label">School:</span> <span class="value">{edu.get('schoolName', 'Not provided')}</span></p>
                    <p><span class="label">Degree:</span> <span class="value">{edu.get('educationLevel', 'Not provided')}</span></p>
                    <p><span class="label">Major:</span> <span class="value">{edu.get('major', 'Not provided')}</span></p>
                    <p><span class="label">Graduation Year:</span> <span class="value">{edu.get('graduationYear', 'Not provided')}</span></p>
                </div>
                ''' for i, edu in enumerate(application_data.get('education', []))]) or '<p>No education information provided</p>'}
            </div>
            
            <div class="section">
                <h2>Work Experience</h2>
                {"".join([f'''
                <div class="subsection">
                    <h3>Experience #{i+1}</h3>
                    <p><span class="label">Employer:</span> <span class="value">{exp.get('employer', 'Not provided')}</span></p>
                    <p><span class="label">Job Title:</span> <span class="value">{exp.get('jobTitle', 'Not provided')}</span></p>
                    <p><span class="label">Dates:</span> <span class="value">{exp.get('startDate', 'Not provided')} to {exp.get('currentJob', False) and 'Present' or exp.get('endDate', 'Not provided')}</span></p>
                    <p><span class="label">Description:</span> <span class="value">{exp.get('description', 'Not provided')}</span></p>
                </div>
                ''' for i, exp in enumerate(application_data.get('experience', []))]) or '<p>No work experience provided</p>'}
            </div>
            
            <div class="section">
                <h2>Certifications</h2>
                {"".join([f'''
                <div class="subsection">
                    <h3>Certification #{i+1}</h3>
                    <p><span class="label">Certification:</span> <span class="value">{cert.get('certificationName', 'Not provided')}</span></p>
                    <p><span class="label">Issuing Organization:</span> <span class="value">{cert.get('issuingOrg', 'Not provided')}</span></p>
                    <p><span class="label">Date Obtained:</span> <span class="value">{cert.get('dateObtained', 'Not provided')}</span></p>
                </div>
                ''' for i, cert in enumerate(application_data.get('certifications', []))]) or '<p>No certifications provided</p>'}
            </div>
        </body>
        </html>
        """
    
    def _generate_service_application_html(self, application_data):
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>RenArc Group - Service Inquiry</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                h1 {{ color: #4a622c; border-bottom: 2px solid #d4af37; padding-bottom: 10px; }}
                h2 {{ color: #4a622c; margin-top: 30px; }}
                .section {{ margin-bottom: 20px; }}
                .label {{ font-weight: bold; }}
            </style>
        </head>
        <body>
            <h1>RenArc Group - Service Inquiry</h1>
            
            <div class="section">
                <h2>Contact Information</h2>
                <p><span class="label">Name:</span> {application_data.get('name', '')}</p>
                <p><span class="label">Company:</span> {application_data.get('company', '')}</p>
                <p><span class="label">Email:</span> {application_data.get('email', '')}</p>
                <p><span class="label">Phone:</span> {application_data.get('phone', '')}</p>
            </div>
        </body>
        </html>
        """
    
    def send_email_with_attachment(self, to_email, subject, body, pdf_data, filename):
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_config['EMAIL_ADDRESS']
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Attach PDF
            part = MIMEApplication(pdf_data.read(), Name=filename)
            part['Content-Disposition'] = f'attachment; filename="{filename}"'
            msg.attach(part)
            
            # Connect to server and send email
            server = smtplib.SMTP(self.email_config['SMTP_SERVER'], self.email_config['SMTP_PORT'])
            server.starttls()
            server.login(self.email_config['EMAIL_ADDRESS'], self.email_config['EMAIL_PASSWORD'])
            server.send_message(msg)
            server.quit()
            
            return True
        except Exception as e:
            print(f"Error sending email: {e}")
            return False
    
    def send_email(self, to_email, subject, body):
        """Send email without attachment"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_config['EMAIL_ADDRESS']
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Connect to server and send email
            server = smtplib.SMTP(self.email_config['SMTP_SERVER'], self.email_config['SMTP_PORT'])
            server.starttls()
            server.login(self.email_config['EMAIL_ADDRESS'], self.email_config['EMAIL_PASSWORD'])
            server.send_message(msg)
            server.quit()
            
            return True
        except Exception as e:
            print(f"Error sending email to {to_email}: {e}")
            return False
    
    def save_application(self, application_data, form_type="job"):
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name = application_data.get('legalName', application_data.get('name', 'unknown')).replace(' ', '_')
            filename = f"{form_type}_{name}_{timestamp}.json"
            filepath = os.path.join(self.upload_folder, filename)
            
            application_data['form_type'] = form_type
            application_data['submission_date'] = timestamp
            
            with open(filepath, 'w') as f:
                json.dump(application_data, f, indent=2)
            
            return filepath
        except Exception as e:
            print(f"Error saving application: {e}")
            return None
    
    def process_submission(self, application_data, form_type="job"):
        try:
            # Save application to file
            filepath = self.save_application(application_data, form_type)
            if not filepath:
                return False, "Failed to save application"
            
            # Generate PDF
            pdf_buffer = self.generate_pdf(application_data, form_type)
            
            # Email content
            if form_type == "job":
                applicant_email = application_data.get('email', '')
                applicant_name = application_data.get('legalName', 'Applicant')
                pdf_filename = f"RenArc_Job_Application_{applicant_name.replace(' ', '_')}.pdf"
                email_subject = "Thank you for your application to RenArc Group!"
                email_body = f"""Dear {applicant_name},

Thank you for applying to RenArc Group! Your application has been received and is currently under review.

We appreciate your interest in joining our team and will contact you if your qualifications match our current needs.

Best regards,
The RenArc Group Team
"""
                admin_subject = f"New Job Application: {applicant_name}"
                admin_body = f"A new job application has been submitted by {applicant_name} ({applicant_email}).\n\nPlease check the backend system for the complete application."
            
            else:  # service inquiry
                applicant_email = application_data.get('email', '')
                applicant_name = application_data.get('name', 'Inquirer')
                pdf_filename = f"RenArc_Service_Inquiry_{applicant_name.replace(' ', '_')}.pdf"
                email_subject = "Thank you for your inquiry to RenArc Group!"
                email_body = f"""Dear {applicant_name},

Thank you for your service inquiry! We have received your information and will contact you shortly to discuss your needs.

We appreciate your interest in RenArc Group services.

Best regards,
The RenArc Group Team
"""
                admin_subject = f"New Service Inquiry: {applicant_name}"
                admin_body = f"A new service inquiry has been submitted by {applicant_name} ({applicant_email}).\n\nPlease check the backend system for the complete inquiry."
            
            # Save PDF to server first
            pdf_path = os.path.join(self.upload_folder, pdf_filename)
            with open(pdf_path, 'wb') as f:
                f.write(pdf_buffer.getvalue())
            
            # Send thank you email to applicant with PDF attachment
            pdf_buffer.seek(0)  # Reset buffer position
            applicant_email_sent = self.send_email_with_attachment(
                applicant_email, 
                email_subject, 
                email_body, 
                pdf_buffer, 
                pdf_filename
            )
            
            # Send notification to careers@renarcgroup.com (without attachment)
            admin_notification_sent = self.send_email(
                "careers@renarcgroup.com",
                admin_subject,
                admin_body
            )
            
            if applicant_email_sent and admin_notification_sent:
                return True, "Submission processed successfully"
            else:
                return False, "Submission saved but email delivery had issues"
                
        except Exception as e:
            print(f"Error processing submission: {e}")
            return False, str(e)