#include <iostream>

#include "../include/algorithm/slipperiness_calculator.h"
#include "../include/algorithm/slipperiness_predictor.h"
#include "../include/algorithm/rest_salt_estimator.h"

// TIP To <b>Run</b> code, press <shortcut actionId="Run"/> or
// click the <icon src="AllIcons.Actions.Execute"/> icon in the gutter.
int main() {
    // TIP Press <shortcut actionId="RenameElement"/> when your caret is at the
    // <b>lang</b> variable name to see how CLion can help you rename it.
    const auto string = "Starting Calculation ";
    std::cout << string << std::endl;

    auto currentSlipperinessRisk = calculateCurrentSlipperinessRisk();
    auto futureSlipperinessRisk = calculateFutureSlipperinessRisk();
    auto restSalt = estimateRestSalt();

    std::cout << "Slipperiness Risk Today: " << currentSlipperinessRisk << std::endl;
    std::cout << "Future Slipperiness Risk: ";
    for (auto it = futureSlipperinessRisk.begin(); it != futureSlipperinessRisk.end(); ++it) {
        std::cout << *it << " ";
    }
    std::cout << std::endl;
    std::cout << "Estimated Rest Salt: ";
    for (auto it = restSalt.begin(); it != restSalt.end(); ++it) {
        std::cout << *it << " ";
    }
    std::cout << std::endl;

    return 0;
}

// TIP See CLion help at <a
// href="https://www.jetbrains.com/help/clion/">jetbrains.com/help/clion/</a>.
//  Also, you can try interactive lessons for CLion by selecting
//  'Help | Learn IDE Features' from the main menu.