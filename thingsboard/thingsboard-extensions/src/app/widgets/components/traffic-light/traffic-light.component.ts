///
/// Copyright © 2023 ThingsBoard, Inc.
///

import { Component, Input, OnInit, ViewEncapsulation } from '@angular/core';

@Component({
  selector: 'traffic-light',
  templateUrl: './traffic-light.component.html',
  styleUrls: [
    './traffic-light.component.scss'
  ],
  encapsulation: ViewEncapsulation.None
})
export class TrafficLightComponent implements OnInit {
  @Input() thresholdGreenYellow: number = 33;
  @Input() thresholdYellowRed: number = 66;
  @Input() value: number = 0;
  isGreenOn: boolean = false;
  isYellowOn: boolean = false;
  isRedOn: boolean = false;


  constructor() {}

  ngOnInit(): void {
    this.update(this.value);
  }

  update(value: number): void {
    this.value = value;
    this.turnOff();

    if (this.value < this.thresholdGreenYellow) {
        this.isGreenOn = true;
    } else if (this.value < this.thresholdYellowRed) {
        this.isYellowOn = true;
    } else {
        this.isRedOn = true;
    }
  }

  setThresholds(thresholdGreenYellow: number, thresholdYellowRed: number): void {
    this.thresholdGreenYellow = thresholdGreenYellow;
    this.thresholdYellowRed = thresholdYellowRed;
    
    this.update(this.value);
  }

  private turnOff(): void {
    this.isGreenOn = false;
    this.isYellowOn = false;
    this.isRedOn = false;
  }
}
