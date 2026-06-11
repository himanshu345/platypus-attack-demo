#include <torch/torch.h>
#include <torch/script.h>

#include "../measure/measure.h"
#include <iostream>
#include <string>

int main(int argc, char* argv[]) {
    if (argc != 2) {
        std::cerr << "usage: " << argv[0] << " <model.pt>\n";
        return -1;
    }

    // Load JIT model
    std::string model_path = argv[1];
    torch::jit::script::Module model;

 try {
    auto module = torch::jit::load(model_path);
    std::cout << "Model loaded successfully\n";
} catch (const c10::Error& e) {
    std::cerr << "Error loading model: " << e.what() << std::endl;
    return -1;
}

    model.eval();

    // Dummy input
    torch::Tensor input = torch::rand({1, 3, 224, 224});

    // Warm-up to avoid cold start noise
    for (int i = 0; i < 10; i++)
        model.forward({input});

    init(); // measurement library init

    const int S = 100;  // samples
    const int N = 50;   // repetitions per sample

    for (int s = 0; s < S; s++) {
        Measurement start = measure();
        for (int i = 0; i < N; i++) {
            model.forward({input});
        }
        Measurement stop = measure();

        Sample sample = convert(start, stop);

        // energy per inference
        double energy = sample.energy / N;

        std::cout << energy << std::endl;
    }

    return 0;
}

