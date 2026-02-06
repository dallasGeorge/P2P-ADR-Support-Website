import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
BASE_URL = "http://127.0.0.1:8000"

class LiveServerTests(unittest.TestCase):

    def setUp(self):
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service)
        self.driver.implicitly_wait(5)

    def tearDown(self):
        self.driver.quit()

    def test01_hcp_login(self):
        driver = self.driver
        driver.get(f"{BASE_URL}/members/login")
        
        driver.find_element(By.NAME, "username").send_keys("doctortest") 
        driver.find_element(By.NAME, "password").send_keys("thisistest")
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        #wait
        driver.implicitly_wait(5)
        WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'All Cases')]")))
        self.assertIn("All Cases", driver.page_source)
    
    def test02_cm_login(self):
        driver = self.driver
        driver.get(f"{BASE_URL}/members/login")
        
        driver.find_element(By.NAME, "username").send_keys("caseManagerTest") 
        driver.find_element(By.NAME, "password").send_keys("testcase")
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Assigned to Me')]")))
        self.assertIn("Assigned to Me", driver.page_source)
    
    def test03_bm_login(self):
        driver = self.driver
        driver.get(f"{BASE_URL}/members/login")
        

        driver.find_element(By.NAME, "username").send_keys("boardmember1") 
        driver.find_element(By.NAME, "password").send_keys("boardmember")
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

        WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Assigned to Me')]")))
        self.assertIn("Assigned to Me", driver.page_source)

    def test04_invalid_login(self):
        driver = self.driver
        driver.get(f"{BASE_URL}/members/login")
        
        driver.find_element(By.NAME, "username").send_keys("wronguser") 
        driver.find_element(By.NAME, "password").send_keys("wrongpassword")
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Invalid username or password')]")))
        self.assertIn("Invalid username or password", driver.page_source)
    def test05_logout(self):
        driver = self.driver
        driver.get(f"{BASE_URL}/members/login")
        
        driver.find_element(By.NAME, "username").send_keys("doctortest") 
        driver.find_element(By.NAME, "password").send_keys("thisistest")
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

        driver.find_element(By.CSS_SELECTOR,'.nav-link.btn.btn-link.p-0').click()
        WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Login')]")))
        self.assertIn("Login", driver.page_source)



    def test06_create_case(self):
        driver = self.driver
        driver.get(f"{BASE_URL}/members/login")
        
        driver.find_element(By.NAME, "username").send_keys("doctortest") 
        driver.find_element(By.NAME, "password").send_keys("thisistest")
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        driver.implicitly_wait(3)
        driver.find_element(By.LINK_TEXT, "Submit New Case").click()
        driver.implicitly_wait(3)
        driver.find_element(By.NAME, "drug_name").send_keys("Test Drug selenium")
        driver.find_element(By.NAME, "patient_age").send_keys("45")
        driver.find_element(By.NAME, "patient_sex").send_keys("Male")
        driver.find_element(By.NAME, "adverse_effect").send_keys("Test Adverse Effect")
        driver.find_element(By.NAME, "patient_context").send_keys("No med history")
        driver.find_element(By.NAME, "comorbidities").send_keys("None")
        driver.find_element(By.NAME, "notes").send_keys("This is a test case submission.")
        submit_button = driver.find_element(By.CSS_SELECTOR, ".btn.btn-success")

        driver.execute_script("arguments[0].click();", submit_button)
        WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Test Drug selenium')]")))
        self.assertIn("Test Drug selenium", driver.page_source)


    def test07_close_case(self):
        #from hcp
        driver = self.driver
        driver.get(f"{BASE_URL}/members/login")
        driver.find_element(By.NAME, "username").send_keys("doctortest")
        driver.find_element(By.NAME, "password").send_keys("thisistest")
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        #go to test drug
        driver.find_element(By.XPATH, "//tr[contains(., 'Test Drug selenium')]//a[text()='View']").click()
        #close case
        close_button = driver.find_element(By.CSS_SELECTOR, ".btn.btn-danger")
        driver.execute_script("arguments[0].click();", close_button)
        WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Closed')]")))
        self.assertIn("Closed", driver.page_source)
    def test08_reopen_case(self):
        #from hcp
        driver = self.driver
        driver.get(f"{BASE_URL}/members/login")
        driver.find_element(By.NAME, "username").send_keys("doctortest")
        driver.find_element(By.NAME, "password").send_keys("thisistest")

        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        #go to test drug
        driver.find_element(By.XPATH, "//tr[contains(., 'Test Drug selenium')]//a[text()='View']").click()
        #reopen case
        reopen_button = driver.find_element(By.CSS_SELECTOR, ".btn.btn-warning")
        driver.execute_script("arguments[0].click();", reopen_button)
        WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Submitted')]")))
        self.assertIn("Submitted", driver.page_source)
    def test09_add_note(self):
        #from hcp
        driver = self.driver
        driver.get(f"{BASE_URL}/members/login")
        driver.find_element(By.NAME, "username").send_keys("doctortest")
        driver.find_element(By.NAME, "password").send_keys("thisistest")
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        #go to test drug
        driver.implicitly_wait(5)
        driver.find_element(By.XPATH, "//tr[contains(., 'Test Drug selenium')]//a[text()='View']").click()
        #add note
        driver.find_element(By.NAME, "new_note").send_keys("This is a test note")
        post_btn = driver.find_element(By.CSS_SELECTOR, ".btn.btn-success.w-100")
        driver.execute_script("arguments[0].click();", post_btn)
        
        # WAIT explicitly for the note to appear in the Case History section
        WebDriverWait(driver, 10).until(
            EC.text_to_be_present_in_element((By.TAG_NAME, "body"), "This is a test note")
        )
        self.assertIn("This is a test note", driver.page_source)
    

    def test10_internal_note(self):

        driver = self.driver
        driver.get(f"{BASE_URL}/members/login")
        driver.find_element(By.NAME, "username").send_keys("caseManagerTest")
        driver.find_element(By.NAME, "password").send_keys("testcase")

        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

        driver.find_element(By.XPATH, "//tr[contains(., 'Test Drug selenium')]//a[text()='View']").click()
 
        driver.implicitly_wait(1)


        note_input = driver.find_element(By.XPATH, "//input[@placeholder='Type internal note...']")
        note_input.send_keys("guys whats your opinion on this case?")
        
        send_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Send')]")
        driver.execute_script("arguments[0].click();", send_button)
        

        WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'mb-2')][contains(., 'guys whats your opinion on this case?')]")))
        self.assertIn("guys whats your opinion on this case?", driver.page_source)

    def test11_assign_board(self):

        driver = self.driver
        driver.get(f"{BASE_URL}/members/login")
        driver.find_element(By.NAME, "username").send_keys("caseManagerTest")
        driver.find_element(By.NAME, "password").send_keys("testcase")
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        #go to test drug
        driver.find_element(By.XPATH, "//tr[contains(., 'Test Drug selenium')]//a[text()='View']").click()
        #assign case
        bm_dropdown = Select(driver.find_element(By.NAME, "board_member")) # Adjust NAME based on your HTML
        bm_dropdown.select_by_visible_text("boardmember1")
        assign_btn = driver.find_element(By.XPATH, "//button[normalize-space()='Assign']")
        driver.execute_script("arguments[0].click();", assign_btn)
        WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'boardmember1')]")))
        self.assertIn("boardmember1", driver.page_source)
    def test12_assign_case(self):
        #from case manager
        driver = self.driver
        driver.get(f"{BASE_URL}/members/login")
        driver.find_element(By.NAME, "username").send_keys("caseManagerTest")
        driver.find_element(By.NAME, "password").send_keys("testcase")
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        #go to test drug
        driver.find_element(By.XPATH, "//tr[contains(., 'Test Drug selenium')]//a[text()='View']").click()
        #assign case to self
        cs_dropdown = Select(driver.find_element(By.NAME, "collab_manager")) 
        cs_dropdown.select_by_visible_text("caseManagerTest2")
        assign_manager_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Assign Manager')]")
        driver.execute_script("arguments[0].click();", assign_manager_btn)
        WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'caseManagerTest2')]")))
        self.assertIn("caseManagerTest2", driver.page_source)
    def test13_board_final_answer(self):
            driver = self.driver

            driver.get(f"{BASE_URL}/members/login")
            driver.find_element(By.NAME, "username").send_keys("boardmember1")
            driver.find_element(By.NAME, "password").send_keys("boardmember")
            driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

            view_btn = driver.find_element(By.XPATH, "//tr[contains(., 'Test Drug selenium')]//a[contains(text(), 'View')]")
            driver.execute_script("arguments[0].click();", view_btn)
            
            final_answer_input = driver.find_element(By.CSS_SELECTOR, "textarea[placeholder='Final answer to the case...']")
            final_answer_input.send_keys("lower dosage might help reduce side effects")
            
            
            submit_final_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Submit Final Answer')]")
            driver.execute_script("arguments[0].click();", submit_final_btn)
            WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Answered')]")))

            self.assertIn("Answered", driver.page_source)
if __name__ == "__main__":
    unittest.main()