
# Provincial HRMS - Employee Management System 🏛️

A centralized, automated Human Resources platform developed during my internship at the **Province **. This system replaces manual paper-based processes with a modern digital workflow for tracking personnel, absences, and official documentation.

## 🔗 Project Links
- **Source Code:** [https://github.com/DarbaliNouhayla/Provincial-HRMS](https://github.com/DarbaliNouhayla/Provincial-HRMS)


---

## ✨ Key Features & PDF Reporting

This application was built to handle high-stakes administrative data with a focus on ease of use and professional reporting.

### 📄 Advanced PDF Export Module
One of the core strengths of this system is the **automated report generation** powered by `ReportLab`. 
- **Employee Directories:** Export full lists of personnel filtered by department.
- **Leave Summaries:** Generate official PDF documents for approved annual and exceptional leaves.
- **Archiving:** All reports are formatted for official administrative standards, making them ready for instant printing or digital archiving.

### 📅 Leave & absence tracking
- **Dynamic Workflows:** Employees submit requests; Managers receive them instantly for validation or rejection.
- **Status Monitoring:** Real-time visibility into pending, approved, or rejected requests.

### 🏥 Medical Certificate Management
- **Secure Handling:** Employees can upload medical certificates directly.
- **Verification:** Integrated dashboard for HR Managers to validate medical documents and link them to employee records.

---

## 🛠️ Technical Stack
- **Backend:** Django (MVT Architecture)
- **Database:** MySQL / SQLite
- **PDF Engine:** ReportLab
- **Security:** Role-Based Access Control (RBAC) & Environment Variables (`python-dotenv`)
- **UI/UX:** Bootstrap 5, Custom CSS, JavaScript

## ⚙️ Local Setup
1. **Clone the repo:**
   ```bash
   git clone [https://github.com/DarbaliNouhayla/Provincial-HRMS.git](https://github.com/DarbaliNouhayla/Provincial-HRMS.git)
   cd Provincial-HRMS
