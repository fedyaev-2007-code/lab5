#include <iostream>
#include <vector>
#include <algorithm>
#include <fstream>
#include <string>
#include <queue>
#include <chrono>

using namespace std;

struct Weather {
    int id;
    int ts;
    float temp;
    int hum;
    float press;
    float wind;
};

double get_field(const Weather& w, int idx) {
    if (idx == 0) return (double)w.id;
    if (idx == 1) return (double)w.ts;
    if (idx == 2) return (double)w.temp;
    if (idx == 3) return (double)w.hum;
    if (idx == 4) return (double)w.press;
    return (double)w.wind;
}

struct Node {
    Weather data;
    int file_idx;
    int key_idx;
    bool operator>(const Node& other) const {
        return get_field(data, key_idx) > get_field(other.data, key_idx);
    }
};

void fast_sort(int sort_idx) {
    auto s1 = chrono::high_resolution_clock::now();
    ifstream in("data.bin", ios::binary);
    const int MEM = 100 * 1024 * 1024;
    int cap = MEM / sizeof(Weather);
    vector<Weather> buffer(cap);
    vector<string> temps;

    while (in.read((char*)buffer.data(), cap * sizeof(Weather)) || in.gcount() > 0) {
        int cnt = in.gcount() / sizeof(Weather);
        if (cnt <= 0) break;
        buffer.resize(cnt);
        sort(buffer.begin(), buffer.end(), [sort_idx](const Weather& a, const Weather& b) {
            return get_field(a, sort_idx) < get_field(b, sort_idx);
        });
        string n = "p_" + to_string(temps.size()) + ".tmp";
        ofstream out(n, ios::binary);
        out.write((char*)buffer.data(), cnt * sizeof(Weather));
        temps.push_back(n);
    }
    in.close();
    auto s2 = chrono::high_resolution_clock::now();

    auto m1 = chrono::high_resolution_clock::now();
    priority_queue<Node, vector<Node>, greater<Node>> pq;
    vector<ifstream*> streams;
    ofstream res("sorted_cpp.txt");
    res << "id_датчика,время,температура,влажность,давление,скорость_ветра\n";

    for (int i = 0; i < temps.size(); ++i) {
        ifstream* s = new ifstream(temps[i], ios::binary);
        Weather w;
        if (s->read((char*)&w, sizeof(Weather))) pq.push({w, i, sort_idx});
        streams.push_back(s);
    }

    while (!pq.empty()) {
        Node top = pq.top(); pq.pop();
        res << top.data.id << "," << top.data.ts << "," << top.data.temp << ","
            << top.data.hum << "," << top.data.press << "," << top.data.wind << "\n";
        Weather next_w;
        if (streams[top.file_idx]->read((char*)&next_w, sizeof(Weather))) {
            pq.push({next_w, top.file_idx, sort_idx});
        }
    }
    for (auto s : streams) { s->close(); delete s; }
    for (auto t : temps) remove(t.c_str());
    auto m2 = chrono::high_resolution_clock::now();

    cout << chrono::duration<double>(s2 - s1).count() << endl;
    cout << chrono::duration<double>(m2 - m1).count() << endl;
}

int main(int argc, char* argv[]) {
    int key = (argc > 1) ? stoi(argv[1]) : 2;
    fast_sort(key);
    return 0;
}