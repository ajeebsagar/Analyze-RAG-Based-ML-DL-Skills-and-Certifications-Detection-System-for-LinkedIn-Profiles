import time
import json
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import requests
from urllib.parse import urlparse
import logging
from config import Config

class LinkedInScraper:
    def __init__(self):
        self.config = Config()
        self.driver = None
        self.setup_logging()
        
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('linkedin_scraper.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_driver(self):
        """Setup Chrome driver with appropriate options"""
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--disable-plugins")
        chrome_options.add_argument("--disable-images")
        chrome_options.add_argument("--disable-javascript")
        chrome_options.add_argument("--disable-web-security")
        chrome_options.add_argument("--allow-running-insecure-content")
        chrome_options.add_argument("--disable-features=VizDisplayCompositor")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_experimental_option("prefs", {
            "profile.default_content_setting_values.notifications": 2,
            "profile.default_content_settings.popups": 0,
            "profile.managed_default_content_settings.images": 2
        })
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
    def login_to_linkedin(self):
        """Login to LinkedIn using credentials from config"""
        try:
            if not self.config.LINKEDIN_EMAIL or not self.config.LINKEDIN_PASSWORD:
                self.logger.warning("LinkedIn credentials not found in config")
                return False
                
            self.driver.get("https://www.linkedin.com/login")
            time.sleep(5)  # Increased wait time
            
            # Try multiple selectors for email field
            email_field = None
            email_selectors = [
                (By.ID, "username"),
                (By.NAME, "session_key"),
                (By.CSS_SELECTOR, "input[type='email']"),
                (By.CSS_SELECTOR, "input[name='session_key']")
            ]
            
            for selector_type, selector_value in email_selectors:
                try:
                    email_field = self.driver.find_element(selector_type, selector_value)
                    if email_field:
                        break
                except:
                    continue
            
            if not email_field:
                self.logger.error("Could not find email field")
                return False
                
            # Clear and enter email
            email_field.clear()
            email_field.send_keys(self.config.LINKEDIN_EMAIL)
            time.sleep(1)
            
            # Try multiple selectors for password field
            password_field = None
            password_selectors = [
                (By.ID, "password"),
                (By.NAME, "session_password"),
                (By.CSS_SELECTOR, "input[type='password']"),
                (By.CSS_SELECTOR, "input[name='session_password']")
            ]
            
            for selector_type, selector_value in password_selectors:
                try:
                    password_field = self.driver.find_element(selector_type, selector_value)
                    if password_field:
                        break
                except:
                    continue
            
            if not password_field:
                self.logger.error("Could not find password field")
                return False
                
            # Clear and enter password
            password_field.clear()
            password_field.send_keys(self.config.LINKEDIN_PASSWORD)
            time.sleep(1)
            
            # Try multiple selectors for login button
            login_button = None
            button_selectors = [
                (By.CSS_SELECTOR, "button[type='submit']"),
                (By.CSS_SELECTOR, "button[aria-label*='Sign in']"),
                (By.CSS_SELECTOR, "button:contains('Sign in')"),
                (By.XPATH, "//button[contains(text(), 'Sign in')]"),
                (By.XPATH, "//button[contains(text(), 'Sign')]")
            ]
            
            for selector_type, selector_value in button_selectors:
                try:
                    login_button = self.driver.find_element(selector_type, selector_value)
                    if login_button:
                        break
                except:
                    continue
            
            if not login_button:
                self.logger.error("Could not find login button")
                return False
                
            # Click login button
            login_button.click()
            time.sleep(8)  # Increased wait time for login
            
            # Check if login was successful
            current_url = self.driver.current_url
            if any(success_indicator in current_url for success_indicator in ["feed", "mynetwork", "messaging", "notifications"]):
                self.logger.info("Successfully logged into LinkedIn")
                return True
            elif "checkpoint" in current_url or "challenge" in current_url:
                self.logger.warning("LinkedIn security checkpoint detected. Manual intervention may be required.")
                # Wait a bit longer and check again
                time.sleep(10)
                current_url = self.driver.current_url
                if any(success_indicator in current_url for success_indicator in ["feed", "mynetwork", "messaging", "notifications"]):
                    self.logger.info("Login successful after security checkpoint")
                    return True
                return False
            else:
                self.logger.error(f"Failed to login to LinkedIn. Current URL: {current_url}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error during login: {str(e)}")
            return False
    
    def clean_linkedin_url(self, url):
        """Clean and standardize LinkedIn URL"""
        if not url:
            return None
            
        # Remove query parameters and fragments
        parsed = urlparse(url)
        clean_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
        
        # Ensure it's a valid LinkedIn profile URL
        if "linkedin.com/in/" not in clean_url:
            return None
            
        return clean_url
    
    def scrape_profile(self, profile_url):
        """Scrape a single LinkedIn profile"""
        try:
            clean_url = self.clean_linkedin_url(profile_url)
            if not clean_url:
                self.logger.warning(f"Invalid LinkedIn URL: {profile_url}")
                return None
            
            self.driver.get(clean_url)
            time.sleep(self.config.REQUEST_DELAY)
            
            # Wait for page to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Get page source and parse with BeautifulSoup
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            profile_data = {
                'url': clean_url,
                'name': self._extract_name(soup),
                'headline': self._extract_headline(soup),
                'location': self._extract_location(soup),
                'about': self._extract_about(soup),
                'experience': self._extract_experience(soup),
                'education': self._extract_education(soup),
                'skills': self._extract_skills(soup),
                'certifications': self._extract_certifications(soup),
                'courses': self._extract_courses(soup),
                'projects': self._extract_projects(soup),
                'publications': self._extract_publications(soup),
                'languages': self._extract_languages(soup),
                'volunteer': self._extract_volunteer(soup),
                'organizations': self._extract_organizations(soup),
                'scraped_at': pd.Timestamp.now().isoformat()
            }
            
            self.logger.info(f"Successfully scraped profile: {profile_data['name']}")
            return profile_data
            
        except Exception as e:
            self.logger.error(f"Error scraping profile {profile_url}: {str(e)}")
            return None
    
    def _extract_name(self, soup):
        """Extract profile name"""
        try:
            name_element = soup.find('h1', class_='text-heading-xlarge')
            if name_element:
                return name_element.get_text(strip=True)
            
            # Alternative selectors
            name_selectors = [
                'h1[class*="text-heading"]',
                'h1[class*="pv-text-details"]',
                '.pv-text-details__left-panel h1'
            ]
            
            for selector in name_selectors:
                element = soup.select_one(selector)
                if element:
                    return element.get_text(strip=True)
                    
            return "Name not found"
        except:
            return "Name not found"
    
    def _extract_headline(self, soup):
        """Extract profile headline"""
        try:
            headline_element = soup.find('div', class_='text-body-medium')
            if headline_element:
                return headline_element.get_text(strip=True)
            
            # Alternative selectors
            headline_selectors = [
                '.pv-text-details__left-panel .text-body-medium',
                '[class*="pv-text-details"] .text-body-medium'
            ]
            
            for selector in headline_selectors:
                element = soup.select_one(selector)
                if element:
                    return element.get_text(strip=True)
                    
            return "Headline not found"
        except:
            return "Headline not found"
    
    def _extract_location(self, soup):
        """Extract profile location"""
        try:
            location_element = soup.find('span', class_='text-body-small')
            if location_element:
                return location_element.get_text(strip=True)
            return "Location not found"
        except:
            return "Location not found"
    
    def _extract_about(self, soup):
        """Extract about section"""
        try:
            about_element = soup.find('div', {'data-section': 'summary'})
            if about_element:
                return about_element.get_text(strip=True)
            return "About section not found"
        except:
            return "About section not found"
    
    def _extract_experience(self, soup):
        """Extract work experience"""
        try:
            experience_section = soup.find('section', {'id': 'experience'})
            if not experience_section:
                return []
            
            experiences = []
            experience_items = experience_section.find_all('li', class_='artdeco-list__item')
            
            for item in experience_items:
                try:
                    title = item.find('h3').get_text(strip=True) if item.find('h3') else "N/A"
                    company = item.find('p', class_='pv-entity__secondary-title').get_text(strip=True) if item.find('p', class_='pv-entity__secondary-title') else "N/A"
                    duration = item.find('span', class_='pv-entity__date-range').get_text(strip=True) if item.find('span', class_='pv-entity__date-range') else "N/A"
                    
                    experiences.append({
                        'title': title,
                        'company': company,
                        'duration': duration
                    })
                except:
                    continue
            
            return experiences
        except:
            return []
    
    def _extract_education(self, soup):
        """Extract education information"""
        try:
            education_section = soup.find('section', {'id': 'education'})
            if not education_section:
                return []
            
            education_items = []
            schools = education_section.find_all('li', class_='pv-education-entity')
            
            for school in schools:
                try:
                    school_name = school.find('h3').get_text(strip=True) if school.find('h3') else "N/A"
                    degree = school.find('p', class_='pv-entity__secondary-title').get_text(strip=True) if school.find('p', class_='pv-entity__secondary-title') else "N/A"
                    field = school.find('p', class_='pv-entity__degree-name').get_text(strip=True) if school.find('p', class_='pv-entity__degree-name') else "N/A"
                    years = school.find('p', class_='pv-entity__dates').get_text(strip=True) if school.find('p', class_='pv-entity__dates') else "N/A"
                    
                    education_items.append({
                        'school': school_name,
                        'degree': degree,
                        'field': field,
                        'years': years
                    })
                except:
                    continue
            
            return education_items
        except:
            return []
    
    def _extract_skills(self, soup):
        """Extract skills"""
        try:
            skills_section = soup.find('section', {'class': 'pv-skill-categories-section'})
            if not skills_section:
                return []
            
            skills = []
            skill_items = skills_section.find_all('span', class_='pv-skill-category-entity__name-text')
            
            for skill in skill_items:
                skills.append(skill.get_text(strip=True))
            
            return skills
        except:
            return []
    
    def _extract_certifications(self, soup):
        """Extract certifications"""
        try:
            cert_section = soup.find('section', {'id': 'certifications'})
            if not cert_section:
                return []
            
            certifications = []
            cert_items = cert_section.find_all('li', class_='pv-certification-entity')
            
            for cert in cert_items:
                try:
                    name = cert.find('h3').get_text(strip=True) if cert.find('h3') else "N/A"
                    issuer = cert.find('p', class_='pv-certification-entity__authority').get_text(strip=True) if cert.find('p', class_='pv-certification-entity__authority') else "N/A"
                    date = cert.find('p', class_='pv-certification-entity__date-range').get_text(strip=True) if cert.find('p', class_='pv-certification-entity__date-range') else "N/A"
                    
                    certifications.append({
                        'name': name,
                        'issuer': issuer,
                        'date': date
                    })
                except:
                    continue
            
            return certifications
        except:
            return []
    
    def _extract_courses(self, soup):
        """Extract courses"""
        try:
            courses_section = soup.find('section', {'id': 'courses'})
            if not courses_section:
                return []
            
            courses = []
            course_items = courses_section.find_all('li', class_='pv-course-entity')
            
            for course in course_items:
                try:
                    name = course.find('h3').get_text(strip=True) if course.find('h3') else "N/A"
                    number = course.find('p', class_='pv-course-entity__course-number').get_text(strip=True) if course.find('p', class_='pv-course-entity__course-number') else "N/A"
                    
                    courses.append({
                        'name': name,
                        'number': number
                    })
                except:
                    continue
            
            return courses
        except:
            return []
    
    def _extract_projects(self, soup):
        """Extract projects"""
        try:
            projects_section = soup.find('section', {'id': 'projects'})
            if not projects_section:
                return []
            
            projects = []
            project_items = projects_section.find_all('li', class_='pv-project-entity')
            
            for project in project_items:
                try:
                    name = project.find('h3').get_text(strip=True) if project.find('h3') else "N/A"
                    description = project.find('p', class_='pv-project-entity__description').get_text(strip=True) if project.find('p', class_='pv-project-entity__description') else "N/A"
                    
                    projects.append({
                        'name': name,
                        'description': description
                    })
                except:
                    continue
            
            return projects
        except:
            return []
    
    def _extract_publications(self, soup):
        """Extract publications"""
        try:
            pub_section = soup.find('section', {'id': 'publications'})
            if not pub_section:
                return []
            
            publications = []
            pub_items = pub_section.find_all('li', class_='pv-publication-entity')
            
            for pub in pub_items:
                try:
                    title = pub.find('h3').get_text(strip=True) if pub.find('h3') else "N/A"
                    publisher = pub.find('p', class_='pv-publication-entity__publisher').get_text(strip=True) if pub.find('p', class_='pv-publication-entity__publisher') else "N/A"
                    date = pub.find('p', class_='pv-publication-entity__date-range').get_text(strip=True) if pub.find('p', class_='pv-publication-entity__date-range') else "N/A"
                    
                    publications.append({
                        'title': title,
                        'publisher': publisher,
                        'date': date
                    })
                except:
                    continue
            
            return publications
        except:
            return []
    
    def _extract_languages(self, soup):
        """Extract languages"""
        try:
            lang_section = soup.find('section', {'id': 'languages'})
            if not lang_section:
                return []
            
            languages = []
            lang_items = lang_section.find_all('li', class_='pv-accomplishment-entity')
            
            for lang in lang_items:
                try:
                    name = lang.find('h3').get_text(strip=True) if lang.find('h3') else "N/A"
                    proficiency = lang.find('p', class_='pv-accomplishment-entity__proficiency').get_text(strip=True) if lang.find('p', class_='pv-accomplishment-entity__proficiency') else "N/A"
                    
                    languages.append({
                        'name': name,
                        'proficiency': proficiency
                    })
                except:
                    continue
            
            return languages
        except:
            return []
    
    def _extract_volunteer(self, soup):
        """Extract volunteer experience"""
        try:
            vol_section = soup.find('section', {'id': 'volunteer-experience'})
            if not vol_section:
                return []
            
            volunteer = []
            vol_items = vol_section.find_all('li', class_='pv-volunteer-entity')
            
            for vol in vol_items:
                try:
                    role = vol.find('h3').get_text(strip=True) if vol.find('h3') else "N/A"
                    organization = vol.find('p', class_='pv-volunteer-entity__organization').get_text(strip=True) if vol.find('p', class_='pv-volunteer-entity__organization') else "N/A"
                    duration = vol.find('p', class_='pv-volunteer-entity__date-range').get_text(strip=True) if vol.find('p', class_='pv-volunteer-entity__date-range') else "N/A"
                    
                    volunteer.append({
                        'role': role,
                        'organization': organization,
                        'duration': duration
                    })
                except:
                    continue
            
            return volunteer
        except:
            return []
    
    def _extract_organizations(self, soup):
        """Extract organizations"""
        try:
            org_section = soup.find('section', {'id': 'organizations'})
            if not org_section:
                return []
            
            organizations = []
            org_items = org_section.find_all('li', class_='pv-accomplishment-entity')
            
            for org in org_items:
                try:
                    name = org.find('h3').get_text(strip=True) if org.find('h3') else "N/A"
                    role = org.find('p', class_='pv-accomplishment-entity__role').get_text(strip=True) if org.find('p', class_='pv-accomplishment-entity__role') else "N/A"
                    
                    organizations.append({
                        'name': name,
                        'role': role
                    })
                except:
                    continue
            
            return organizations
        except:
            return []
    
    def scrape_multiple_profiles(self, profile_urls, max_profiles=None):
        """Scrape multiple LinkedIn profiles"""
        if max_profiles:
            profile_urls = profile_urls[:max_profiles]
        
        scraped_profiles = []
        
        for i, url in enumerate(profile_urls):
            self.logger.info(f"Scraping profile {i+1}/{len(profile_urls)}: {url}")
            
            profile_data = self.scrape_profile(url)
            if profile_data:
                scraped_profiles.append(profile_data)
            
            # Add delay between requests
            if i < len(profile_urls) - 1:
                time.sleep(self.config.REQUEST_DELAY)
        
        return scraped_profiles
    
    def save_profiles(self, profiles, output_file="scraped_profiles.json"):
        """Save scraped profiles to JSON file"""
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(profiles, f, indent=2, ensure_ascii=False)
            self.logger.info(f"Saved {len(profiles)} profiles to {output_file}")
        except Exception as e:
            self.logger.error(f"Error saving profiles: {str(e)}")
    
    def close(self):
        """Close the browser driver"""
        if self.driver:
            self.driver.quit()
            self.logger.info("Browser driver closed")

if __name__ == "__main__":
    # Example usage
    scraper = LinkedInScraper()
    
    try:
        scraper.setup_driver()
        if scraper.login_to_linkedin():
            # Read URLs from CSV
            df = pd.read_csv('jsr.csv', header=None)
            profile_urls = df[0].tolist()
            
            # Scrape profiles
            profiles = scraper.scrape_multiple_profiles(profile_urls, max_profiles=5)
            
            # Save results
            scraper.save_profiles(profiles)
            
            print(f"Successfully scraped {len(profiles)} profiles")
        else:
            print("Failed to login to LinkedIn")
    
    except Exception as e:
        print(f"Error: {str(e)}")
    
    finally:
        scraper.close()
