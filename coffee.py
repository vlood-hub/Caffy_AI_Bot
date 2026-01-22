import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
import time
import json
import os
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

def scrape_coffees_with_selenium():
    """
    Scrapes coffee data from the Kaffeerösterei Kirmse website
    """
    coffees = {}

    # Initialize Selenium WebDriver (Chrome)
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")

    driver = webdriver.Chrome(options=options)

    try:
        base_url = "https://www.kaffeeroesterei-kirmse.de/kaffee"
        coffee_urls = set()

        # Scrape multiple pages
        for page_num in range(1, 5):  # Pages 1-4
            if page_num == 1:
                url = base_url
            else:
                url = f"{base_url}?p={page_num}"

            print(f"Scraping page {page_num}...")
            driver.get(url)

            # Wait for page to load and scroll to load more products
            time.sleep(2)

            # Scroll down to load lazy-loaded products
            for _ in range(3):
                driver.execute_script("window.scrollBy(0, window.innerHeight);")
                time.sleep(0.5)

            # Get page source and parse with BeautifulSoup
            page_source = driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')

            # Find all product links in the page
            all_links = soup.find_all('a', href=True)

            for link in all_links:
                href = link['href']
                # Extract only individual product pages (not categories)
                if '/kaffee' in href and '-' in href.split('/')[-1]:
                    # Skip category pages
                    if not any(cat in href for cat in ['kaffee-aus-', 'kaffee-im-', 'kaffeemischungen',
                                                         'kaffee-raritaeten', 'entkoffeinierter']):
                        if href.startswith('http'):
                            coffee_urls.add(href)
                        else:
                            coffee_urls.add('https://www.kaffeeroesterei-kirmse.de' + href)

        coffee_urls = list(coffee_urls)
        print(f"Found {len(coffee_urls)} total coffee product links\n")

        # Visit each coffee product page
        for idx, coffee_url in enumerate(coffee_urls, 1):
            try:
                print(f"Processing {idx}/{len(coffee_urls)}: {coffee_url.split('/')[-1]}")
                driver.get(coffee_url)
                time.sleep(2)

                # Get product name
                try:
                    name_element = driver.find_element(By.CSS_SELECTOR, "h1")
                    product_name = name_element.text.strip()
                except:
                    product_name = coffee_url.split("/")[-1].replace("-", " ").title()

                # Extract description
                description = ""
                try:
                    desc_sections = driver.find_elements(By.CSS_SELECTOR, "p")
                    if desc_sections:
                        desc_texts = []
                        for p in desc_sections[:3]:
                            text = p.text.strip()
                            if len(text) > 30 and text not in desc_texts and not text.startswith('slide'):
                                desc_texts.append(text)
                        description = " ".join(desc_texts)
                except:
                    pass

                # Extract description from specific selector
                description_detail = ""
                try:
                    desc_elem = driver.find_element(By.CSS_SELECTOR, "#description-tab-pane > div.offcanvas-body > div > div.product-detail-description-text")
                    description_detail = desc_elem.text.strip()
                except:
                    pass

                # Extract properties from HTML table
                properties = {}
                try:
                    # Find all table elements
                    tables = driver.find_elements(By.CSS_SELECTOR, "table")
                    for table in tables:
                        rows = table.find_elements(By.CSS_SELECTOR, "tr")
                        for row in rows:
                            # Get cells
                            cells = row.find_elements(By.CSS_SELECTOR, "td, th")
                            if len(cells) == 2:
                                key = cells[0].text.strip()
                                value = cells[1].text.strip()
                                # Clean up key and value
                                if key:
                                    key = key.replace(":", "").strip()
                                if key and value and len(key) > 1 and len(value) > 1:
                                    properties[key] = value
                except Exception as e:
                    pass

                # Store in dictionary ONLY if "Trocknung" property exists
                if product_name and "Trocknung" in properties:
                    coffees[product_name] = {
                        "url": coffee_url,
                        "description_detail": description_detail,
                        "properties": properties
                    }
                    print(f"  ✓ Scraped: {product_name}")
                    print(f"    Properties ({len(properties)}): {list(properties.keys())[:3]}...")
                elif product_name:
                    print(f"  ⊘ Skipped (no 'Trocknung'): {product_name}")

            except Exception as e:
                print(f"  ✗ Error: {str(e)}")

        print(f"\n\n✓ Successfully scraped {len(coffees)} coffees!")

    except Exception as e:
        print(f"Selenium error: {str(e)}")
    finally:
        try:
            driver.quit()
        except:
            pass

    return coffees


def wrap_text(text, max_chars=50):
    """Wrap long text into multiple lines"""
    if len(text) <= max_chars:
        return text

    words = text.split()
    lines = []
    current_line = []

    for word in words:
        current_line.append(word)
        if len(' '.join(current_line)) > max_chars:
            if len(current_line) > 1:
                current_line.pop()
                lines.append(' '.join(current_line))
                current_line = [word]
            else:
                lines.append(word)
                current_line = []

    if current_line:
        lines.append(' '.join(current_line))

    return '\n'.join(lines)


def save_to_json(coffees, filename='coffees.json'):
    """Save the collected coffee data to a JSON file"""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(coffees, f, ensure_ascii=False, indent=2)
        print(f"\n✓ Saved {len(coffees)} coffees to {filename}")
    except Exception as e:
        print(f"Error saving to JSON: {str(e)}")


def generate_coffee_pdfs(coffees_file='coffees.json', output_folder='data/coffee_brief'):
    """Generate PDF briefsheets for each coffee"""

    # Create output folder if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)

    try:
        # Load coffee data
        with open(coffees_file, 'r', encoding='utf-8') as f:
            coffees = json.load(f)

        print(f"\nGenerating PDFs for {len(coffees)} coffees...")

        for coffee_name, coffee_data in coffees.items():
            try:
                # Create PDF filename
                pdf_filename = os.path.join(output_folder, f"{coffee_name.replace(' ', '_').replace('/', '_')}.pdf")

                # Check if PDF already exists
                if os.path.exists(pdf_filename):
                    print(f"  ⊘ Already exists: {coffee_name}")
                    continue

                # Create PDF document
                doc = SimpleDocTemplate(pdf_filename, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
                elements = []

                # Define styles
                styles = getSampleStyleSheet()
                title_style = ParagraphStyle(
                    'CustomTitle',
                    parent=styles['Heading1'],
                    fontSize=24,
                    textColor=colors.HexColor('#6F4E37'),  # Coffee brown color
                    spaceAfter=12,
                    alignment=TA_CENTER,
                    fontName='Helvetica-Bold'
                )
                heading_style = ParagraphStyle(
                    'CustomHeading',
                    parent=styles['Heading2'],
                    fontSize=14,
                    textColor=colors.HexColor('#8B6F47'),
                    spaceAfter=8,
                    spaceBefore=8,
                    fontName='Helvetica-Bold'
                )
                normal_style = ParagraphStyle(
                    'CustomNormal',
                    parent=styles['Normal'],
                    fontSize=10,
                    alignment=TA_JUSTIFY,
                    spaceAfter=6
                )

                # Add title
                elements.append(Paragraph(f"☕ {coffee_name}", title_style))
                elements.append(Spacer(1, 0.2*inch))

                # Add URL
                url = coffee_data.get('url', '')
                if url:
                    elements.append(Paragraph(f"<b>Produkt-URL:</b> <a href='{url}'>{url}</a>", normal_style))
                    elements.append(Spacer(1, 0.1*inch))

                # Add description detail
                description = coffee_data.get('description_detail', '')
                if description:
                    elements.append(Paragraph("<b>Beschreibung:</b>", heading_style))
                    elements.append(Paragraph(description, normal_style))
                    elements.append(Spacer(1, 0.2*inch))

                # Add properties table
                properties = coffee_data.get('properties', {})
                if properties:
                    elements.append(Paragraph("Produkteigenschaften", heading_style))

                    # Create table data with wrapped text
                    table_data = [['Eigenschaft', 'Wert']]
                    for key, value in properties.items():
                        # Wrap long strings to fit in the table
                        wrapped_key = wrap_text(key, max_chars=30)
                        wrapped_value = wrap_text(value, max_chars=60)
                        table_data.append([wrapped_key, wrapped_value])

                    # Create table with adjusted column widths
                    table = Table(table_data, colWidths=[1.8*inch, 4.2*inch])
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#8B6F47')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 11),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#8B6F47')),
                        ('FONTSIZE', (0, 1), (-1, -1), 8),
                        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F1E8')])
                    ]))
                    elements.append(table)

                # Build PDF
                doc.build(elements)
                print(f"  ✓ Generated: {coffee_name}.pdf")

            except Exception as e:
                print(f"  ✗ Error generating PDF for {coffee_name}: {str(e)}")

        print(f"\n✓ All PDFs saved to {output_folder}")

    except FileNotFoundError:
        print(f"Error: {coffees_file} not found")
    except Exception as e:
        print(f"Error generating PDFs: {str(e)}")


def scrape_and_convert_blogs(output_folder='data/coffee_blogs'):
    """Scrape all 161 articles from 11 blog pages and convert them to PDF"""

    os.makedirs(output_folder, exist_ok=True)

    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")

    driver = webdriver.Chrome(options=options)

    try:
        article_urls = set()
        base_blog_url = "https://www.kaffeeroesterei-kirmse.de/blog?navigation-id=0189f86fe22072f1a285447c7c6fca80&p="

        # Scrape all 11 pages to collect all article links
        print("\n📰 Scraping article pages...")
        for page_num in range(1, 12):  # Pages 1-11
            url = f"{base_blog_url}{page_num}&section-type=default"
            print(f"  Page {page_num}: Collecting articles...")

            driver.get(url)
            time.sleep(3)

            # Wait for articles to load
            try:
                driver.find_elements(By.CSS_SELECTOR, "body > main > div.container-main > div.cms-page > div > div > div > div > div > div > div > div > div.cms-element-product-listing > div > div")
            except:
                pass

            # Find all article containers using the provided selector
            # The selector points to individual article divs, so we get all of them
            article_containers = driver.find_elements(By.CSS_SELECTOR, "body > main > div.container-main > div.cms-page > div > div > div > div > div > div > div > div > div.cms-element-product-listing > div > div")

            print(f"    Found {len(article_containers)} articles on this page")

            # Extract links from each article container
            for container in article_containers:
                try:
                    # Try to find a link in the container
                    link_elem = container.find_element(By.TAG_NAME, "a")
                    href = link_elem.get_attribute("href")

                    if href and not href.startswith('javascript'):
                        # Make absolute URL
                        if not href.startswith('http'):
                            href = 'https://www.kaffeeroesterei-kirmse.de' + href
                        article_urls.add(href)
                except:
                    pass

        article_urls = sorted(list(article_urls))
        print(f"\n✓ Found {len(article_urls)} total articles\n")

        # Visit each article and convert to PDF
        print("📄 Converting articles to PDF...")
        created_count = 0
        skipped_count = 0
        error_count = 0

        for idx, article_url in enumerate(article_urls, 1):
            try:
                url_slug = article_url.split('/')[-1][:40]
                print(f"  [{idx}/{len(article_urls)}] {url_slug}...", end=" ", flush=True)

                driver.get(article_url)
                time.sleep(1.5)

                soup = BeautifulSoup(driver.page_source, 'html.parser')

                # Extract article title
                title = "Article"
                title_elem = soup.find('h1')
                if title_elem:
                    title = title_elem.text.strip()

                # Create PDF filename
                pdf_filename = os.path.join(output_folder, f"{title.replace(' ', '_').replace('/', '_')[:60]}.pdf")

                # Extract all content from the page
                content_parts = []

                # Get all text content
                for elem in soup.find_all(['p', 'h2', 'h3', 'h4', 'li']):
                    text = elem.text.strip()
                    if text and len(text) > 3:
                        # Filter out navigation and UI text
                        if not any(x in text.lower() for x in ['cookie', 'navigation', 'menü', 'datenschutz', 'impressum', 'agb', 'zurück', 'suche']):
                            if text not in content_parts:  # Avoid duplicates
                                content_parts.append(text)

                if not content_parts:
                    print("no content")
                    error_count += 1
                    continue

                # Create PDF
                doc = SimpleDocTemplate(pdf_filename, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
                elements = []

                # Define styles
                styles = getSampleStyleSheet()
                title_style = ParagraphStyle(
                    'ArticleTitle',
                    parent=styles['Heading1'],
                    fontSize=20,
                    textColor=colors.HexColor('#6F4E37'),
                    spaceAfter=12,
                    alignment=TA_CENTER,
                    fontName='Helvetica-Bold'
                )
                heading_style = ParagraphStyle(
                    'ArticleHeading',
                    parent=styles['Heading2'],
                    fontSize=12,
                    textColor=colors.HexColor('#8B6F47'),
                    spaceAfter=8,
                    spaceBefore=8,
                    fontName='Helvetica-Bold'
                )
                normal_style = ParagraphStyle(
                    'ArticleNormal',
                    parent=styles['Normal'],
                    fontSize=9,
                    alignment=TA_JUSTIFY,
                    spaceAfter=8
                )
                source_style = ParagraphStyle(
                    'ArticleSource',
                    parent=styles['Normal'],
                    fontSize=7,
                    textColor=colors.HexColor('#8B6F47'),
                    spaceAfter=8,
                    alignment=TA_CENTER
                )

                # Add title
                elements.append(Paragraph(f"📝 {title}", title_style))
                elements.append(Spacer(1, 0.3*inch))

                # Add content directly without listing
                for i, part in enumerate(content_parts[:50]):
                    try:
                        # Determine if it's a heading or body text based on length
                        if len(part) > 150:
                            elements.append(Paragraph(part, normal_style))
                        elif len(part) > 20:
                            elements.append(Paragraph(part, heading_style))
                        # Skip very short parts (no unnecessary clutter)

                        if i % 15 == 14:  # Add page break every 15 parts
                            elements.append(PageBreak())
                    except:
                        pass

                # Add source URL
                elements.append(Spacer(1, 0.3*inch))
                try:
                    elements.append(Paragraph(f"<i>Quelle: <a href='{article_url}'>{article_url[:70]}</a></i>", source_style))
                except:
                    pass

                # Build PDF
                doc.build(elements)
                print("✓")
                created_count += 1

            except Exception as e:
                print(f"✗ {str(e)[:30]}")
                error_count += 1
                continue

        print(f"\n✓ Done!")
        print(f"  Created: {created_count} new PDFs")
        print(f"  Skipped: {skipped_count} already existed")
        print(f"  Errors:  {error_count}")
        print(f"  Total articles found: {len(article_urls)}")
        print(f"✓ All articles saved to {output_folder}")

    except Exception as e:
        print(f"Article scraping error: {str(e)}")
    finally:
        try:
            driver.quit()
        except:
            pass


def main():
    print("Starting coffee web scraper...\n")

    # Scrape and convert cards
    coffees = scrape_coffees_with_selenium()

    if coffees:
        save_to_json(coffees)
        generate_coffee_pdfs()
    else:
        print("\nNo coffees were scraped.")

    # Scrape and convert blogs
    scrape_and_convert_blogs()


if __name__ == "__main__":
    main()
