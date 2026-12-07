import csv
from datetime import datetime

def load_records(filename):
    with open(filename, "r") as file:
        reader = csv.DictReader(file)
        records = list(reader)

    return records

def find_record(records, call_id):
    for row in records:
        if row["call_id"] == call_id:
            return row

    return None

def find_by_type(records, call_type):
    matching_records = [
        row for row in records if row["call_type"] == call_type
    ]
    return matching_records

def find_by_time_range(records, start_time, end_time):
    matching_records = []

    try:
        start_time = datetime.strptime(start_time, "%H:%M")
        
    except ValueError:
        print("Invalid start_time")
        return matching_records

    try:
        end_time = datetime.strptime(end_time, "%H:%M")
        
    except ValueError:
        print("Invalid end_time")
        return matching_records


    for row in records:     
        try:
            call_time = datetime.strptime(row["call_time"], "%H:%M")
            if call_time >= start_time and call_time <= end_time:
                matching_records.append(row)
        except ValueError:
            print("Invalid call time")

    return matching_records

def find_by_response_time(records, min_time, max_time):
    matching_records = []
    try:
        min_time = float(min_time)
    except ValueError:
        print("Minimum time needs to be a number")
        return matching_records
    try:
        max_time = float(max_time)
    except ValueError:
        print("Max time needs to be a number")
        return matching_records

    if min_time > max_time:
        print("Minimum time cannot exceed maximum time")
        return matching_records

    for row in records:
        try:
            response_time = float(row["response_time"])
            if min_time <= response_time <= max_time:
                matching_records.append(row)
        except ValueError:
            continue        
    return matching_records        

def analyze_records(records):
    rejected_records = 0
    rejection_counts = {
        "invalid_call_type": 0,
        "invalid_response_time": 0,
        "invalid_call_time": 0,
        "non_positive_response_time": 0
    }
    total_calls = 0
    call_counts = {
                "Medical": 0,
                "Fire": 0,
                "Police": 0
           }
    total_response_time = 0
    hour_counts = {}
    for row in records:
        if row.get("call_type") not in call_counts:
            rejected_records += 1
            rejection_counts["invalid_call_type"] += 1
            continue
        try:
            response_time = float(row.get("response_time", ""))    
        except ValueError:
            rejected_records += 1
            rejection_counts["invalid_response_time"] += 1
            continue
        try:
            parsed_time = datetime.strptime(row.get("call_time", ""), "%H:%M")
        except ValueError:
            rejected_records += 1
            rejection_counts["invalid_call_time"] += 1
            continue
        if response_time <= 0:
            rejected_records += 1
            rejection_counts["non_positive_response_time"] += 1
            continue
        total_response_time += response_time
        total_calls += 1
        call_counts[row["call_type"]] += 1
        #hour = row["call_time"].split(":")[0]
        hour = parsed_time.strftime("%H")
        if hour in hour_counts:
            hour_counts[hour] += 1
        else:
            hour_counts[hour] = 1
    if total_calls > 0:
        #print(f'average response time {total_response_time/total_calls:.2f} minutes')
        average_response_time = total_response_time/total_calls
    else:
        #print('No dispatch records found.')
        average_response_time = 0
    if hour_counts:
        busiest_hour = max(hour_counts, key=hour_counts.get)
    else:
        busiest_hour = 0
    #print(f"Total calls: {total_calls}")
    #for category, count in call_counts.items():
    #    print(category, count)
    return { 
            "total_calls": total_calls, 
            "average_response_time": average_response_time, 
            "call_counts": call_counts,      
            "busiest_hour": busiest_hour,
            "hour_counts": hour_counts,
            "rejected_records": rejected_records,
            "rejection_counts": rejection_counts
    }

records = load_records("dispatch_records.csv")

results = find_by_response_time(records, 5, 7)

if results:
    for row in results:
        print(row)
else:
    print("No records found.")



"""
results = analyze_records(records)

#print(f"Total calls: {total_calls}")
#print(f'average response time {average_response_time:.2f} minutes')
#for category, count in call_counts.items():
#    print(category, count)

print(results["total_calls"])
print(f"{results['average_response_time']:.2f}")
print(results["call_counts"])
print(results["busiest_hour"])
print(results["hour_counts"])
print(f"Rejected records: {results['rejected_records']}")
print("\nRejection breakdown:")




for reason, count in results["rejection_counts"].items():
    print(f"{reason}: {count}")

while True: 
    call_id = input("Enter call ID: ")
    if call_id.isdigit() is not True:
        print("Call ID must contain numbers only.")
        continue
    if any(row["call_id"] == call_id for row in records):
        print("Call ID already exists. Try again.")
        continue

    break


while True:
    call_type = input("Enter call type: ")

    if call_type not in ["Medical", "Fire", "Police"]:
        print("Invalid call type. Try again.")
        continue

    break

while True:
    call_time = input("Enter call time (HH:MM): ")

    try:
        datetime.strptime(call_time, "%H:%M")
        break
    except ValueError:
        print("Invalid call time. Use HH:MM format.")

while True:
    response_time = input("Enter response time: ")

    try:
        response_time = float(response_time)

        if response_time <= 0:
            print("Response time must be greater than zero.")
            continue

        break
    except ValueError:
        print("Invalid response time. Please enter a number.")
 

new_record = {
    "call_id": call_id,
    "call_type": call_type,
    "call_time": call_time,
    "response_time": response_time
}
try:
    with open("dispatch_records.csv", "a", newline="") as file: #a for append, newline "" keeps python from doing it, csv handles it
        writer = csv.DictWriter(file, fieldnames=[
            "call_id",
            "call_type",
            "call_time",
            "response_time"
        ])

        writer.writerow(new_record)
        print(new_record)
except OSError as error:
    print(f"Could not save record: {error}")


records = load_records("dispatch_records.csv")

results = find_by_time_range(records, "08:00", "10:00")

if results:
    for row in results:
        print(row)
else:
    print("No records found.")


records = load_records("dispatch_records.csv")

search_id = input("Enter call ID to search: ")

result = find_record(records, search_id)

if result is None:
    print("Record not found.")
else:
    print(result)






records = load_records("dispatch_records.csv")

results = find_by_type(records, "Other")

if results:
    for row in results:
        print(row)
else:
    print("No records found.")


time_value = "08:15"

parsed_time = datetime.strptime(time_value, "%H:%M")

print(parsed_time.hour)



print("=========================")
print("     DISPATCH LOG ANALYZER")
print("=================================")

print("Loading dispatch records...")

try: 
    with open("dispatch_records.csv", "r") as file:
        reader = csv.DictReader(file)


        
        
        total_response_time = 0
        total_calls = 0
        hour_counts = {}
        

            print(f'Call ID: {row["call_id"]} | Type: {row["call_type"]}')
           


            
            total_calls += 1


            hour = row["call_time"].split(":")[0]
            if hour in hour_counts:
                hour_counts[hour] += 1
            else: 
                hour_counts[hour] = 1
        
   
           
        print(f"Total calls: {total_calls}")
        if total_calls > 0:
            print(hour_counts)
            busiest_hour = max(hour_counts, key=hour_counts.get)
            print(f'average response time {total_response_time/total_calls:.2f} minutes')
            print(f'Busiest hour: {busiest_hour}:00')
            print(f'Number of calls: {hour_counts[busiest_hour]}')
       
except FileNotFoundError:
    print("Error: Dispatch records file not found.")
"""