import csv
import json
import os


class FileManager:
    def __init__(self, filename):
        self.filename = filename

    def check_file(self):
        print("Checking file...")
        if os.path.exists(self.filename):
            print(f"File found: {os.path.basename(self.filename)}")
            return True

        print(f"Error: {os.path.basename(self.filename)} not found. Please download the file from LMS.")
        return False

    def create_output_folder(self, folder="output"):
        print("Checking output folder...")
        if not os.path.exists(folder):
            os.makedirs(folder)
            print(f"Output folder created: {folder}/")
        else:
            print(f"Output folder already exists: {folder}/")


class DataLoader:
    def __init__(self, filename):
        self.filename = filename
        self.students = []

    def load(self):
        print("Loading data...")
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                self.students = list(reader)

            print(f"Data loaded successfully: {len(self.students)} students")
            return self.students
        except FileNotFoundError:
            print(f"Error: File '{self.filename}' not found. Please check the filename.")
            return []
        except Exception as error:
            print(f"Unexpected error while loading data: {error}")
            return []

    def preview(self, n=5):
        print(f"First {n} rows:")
        print("-" * 30)
        for student in self.students[:n]:
            print(
                f"{student['student_id']} | {student['age']} | {student['gender']} | "
                f"{student['country']} | GPA: {student['GPA']}"
            )
        print("-" * 30)


class DataAnalyser:
    def __init__(self, students):
        self.students = students

    def analyse(self):
        print("GPA Analysis")
        print("-" * 30)

        gpas = []
        high_performers = 0

        for student in self.students:
            try:
                gpa = float(student["GPA"])
                gpas.append(gpa)
                if gpa > 3.5:
                    high_performers += 1
            except ValueError:
                student_id = student.get("student_id", "Unknown")
                print(f"Warning: could not convert value for student {student_id} — skipping row.")
                continue

        total_students = len(gpas)
        average_gpa = round(sum(gpas) / total_students, 2) if total_students else 0
        max_gpa = max(gpas) if gpas else 0
        min_gpa = min(gpas) if gpas else 0

        result = {
            "analysis": "GPA Statistics",
            "total_students": total_students,
            "average_gpa": average_gpa,
            "max_gpa": max_gpa,
            "min_gpa": min_gpa,
            "high_performers": high_performers,
        }

        print(f"Total students : {result['total_students']}")
        print(f"Average GPA : {result['average_gpa']}")
        print(f"Highest GPA : {result['max_gpa']}")
        print(f"Lowest GPA : {result['min_gpa']}")
        print(f"Students GPA>3.5 : {result['high_performers']}")
        print("-" * 30)

        self.lambda_filter_demo()

        return result

    def lambda_filter_demo(self):
        print("Lambda / Map / Filter")
        print("-" * 30)

        high_gpa = list(filter(lambda s: self._safe_float(s.get("GPA")) > 3.8, self.students))
        gpa_values = list(map(lambda s: self._safe_float(s.get("GPA")), self.students))
        hard_workers = list(filter(lambda s: self._safe_float(s.get("study_hours_per_day")) > 4, self.students))

        print(f"Students with GPA > 3.8 : {len(high_gpa)}")
        print(f"GPA values (first 5) : {gpa_values[:5]}")
        print(f"Students studying > 4 hrs : {len(hard_workers)}")
        print("-" * 30)

    @staticmethod
    def _safe_float(value):
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0


class ResultSaver:
    def __init__(self, result, output_file="output/result.json"):
        self.result = result
        self.output_file = output_file

    def save(self):
        with open(self.output_file, "w", encoding="utf-8") as file:
            json.dump(self.result, file, indent=4)

        print("=" * 30)
        print("ANALYSIS RESULT")
        print("=" * 30)
        print(f"Analysis : {self.result['analysis']}")
        print(f"Total students : {self.result['total_students']}")
        print(f"Average GPA : {self.result['average_gpa']}")
        print(f"Highest GPA : {self.result['max_gpa']}")
        print(f"Lowest GPA : {self.result['min_gpa']}")
        print(f"High performers : {self.result['high_performers']}")
        print("=" * 30)
        print(f"Result saved to {self.output_file}")


if __name__ == "__main__":
    dataset_file = os.environ.get("STUDENTS_CSV", "students.csv")

    file_manager = FileManager(dataset_file)
    file_manager.create_output_folder()

    if file_manager.check_file():
        data_loader = DataLoader(dataset_file)
        students = data_loader.load()

        if students:
            data_loader.preview()
            analyser = DataAnalyser(students)
            result = analyser.analyse()
            saver = ResultSaver(result)
            saver.save()

    print("\nTesting exception handling with wrong file:")
    DataLoader("wrong_file.csv").load()
