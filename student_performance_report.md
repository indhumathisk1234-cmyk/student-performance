# Bangladesh Student Performance Analysis Report

## Executive KPIs
- **Total Students:** 10
- **Average HSC Result:** 4.50
- **Average SSC Result:** 4.46
- **Average Previous GPA:** 4.36
- **Average Study Hours:** 5.08 hrs/day
- **Average Attendance:** 86.90%
- **Top District:** Dhaka (4.97 HSC GPA)

## Data Quality & Validation
- **Rows (raw -> cleaned):** 10 -> 10
- **Validation Passed:** True
- **Cleaning Actions:**
  - Imputed 1 missing value(s) in 'Family_Income' with median (55000.00).

## Exploratory Data Analysis Findings (12 Key Questions)
### 1. What is the total number of students?
There are 10 unique student records in the cleaned dataset.

### 2. What is the average HSC result?
The overall average HSC GPA is 4.50 out of 5.00.

### 3. What is the average SSC result?
The overall average SSC GPA is 4.46 out of 5.00.

### 4. Which district has the highest average HSC result?
Dhaka leads all districts with an average HSC GPA of 4.97.

### 5. What is the relationship between study hours and HSC results?
Study hours show a strong positive correlation (r = 0.9620) with HSC GPA; students studying more hours consistently achieve higher scores.

### 6. What is the relationship between attendance and HSC results?
Attendance correlates strongly and positively with HSC GPA (r = 0.9905), with an average attendance of 86.90%.

### 7. How do public and private school results compare?
Private school students average 4.84 HSC GPA compared to 4.27 for public school students.

### 8. How does parent education relate to academic performance?
Average HSC GPA rises with parental education level (Primary: 3.55, Secondary: 4.05, Higher Secondary: 4.5, Graduate: 4.82, Postgraduate: 4.92).

### 9. How does family income relate to HSC results?
Family income has a positive correlation (r = 0.9107) with HSC GPA (mean monthly income: 51,000 BDT).

### 10. Do students with internet access show different performance?
Yes: students with internet access average 4.76 HSC GPA versus 3.88 for those without internet access.

### 11. How does private tuition relate to HSC results?
Students receiving private tuition average 4.64 HSC GPA compared to 4.28 for those without private tuition.

### 12. What is the relationship between Previous GPA, SSC Result and HSC Result?
All three academic milestones track tightly together (Previous GPA↔HSC r = 0.9944, SSC↔HSC r = 0.9968, Previous GPA↔SSC r = 0.9982), with an average SSC-to-HSC change of +0.04 GPA.
